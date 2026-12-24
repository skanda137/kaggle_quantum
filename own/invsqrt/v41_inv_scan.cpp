// v41: exhaustive value scan of an invsqrt .kmb over every x in [1, max_x] (the verifier runs each x 64 times),
// bit-parallel, phases ignored, HMR outcomes random (several seeds). Own code; read-only mmap.
// Per static 3-qubit op it records, over all lanes where the op executes:
//   fire     (CCX/CCZ: c1&c2 seen; CSWAP: c&(a^b) seen) -> never fires = removable
//   ctl0     a control was seen 0 (per control)       -> never 0 = drop that control
//   eq/cmp   masks of wires w (w != target) with AND == q_w or AND == ~q_w on every executed lane -> CX / CX+X
//   tafter   (CCX) target after the gate seen 1      -> never 1 = HMR + conditioned CZ uncompute (no Toffoli)
//   rate     executed lanes / shots (mean executions per shot, the verifier's cost weight)
// Self-check: x restored and scratch 0 on every lane.
// argv: <invsqrt.kmb> <report out> [seeds]
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <fcntl.h>
#include <random>
#include <stdexcept>
#include <string>
#include <sys/mman.h>
#include <sys/stat.h>
#include <unistd.h>
#include <vector>

using V = uint64_t;
constexpr uint64_t MAX_X = 3133452;

int main( int argc, char** argv )
{
  if ( argc < 3 ) throw std::runtime_error( "argv: <invsqrt.kmb> <report out> [seeds]" );
  int seeds = argc > 3 ? std::stoi( argv[3] ) : 8;
  int fd = open( argv[1], O_RDONLY );
  if ( fd < 0 ) throw std::runtime_error( "cannot open kmb" );
  struct stat st; fstat( fd, &st );
  size_t size = st.st_size;
  auto* m = (uint8_t const*)mmap( nullptr, size, PROT_READ, MAP_PRIVATE, fd, 0 );
  auto u32 = [&]( size_t o ) { uint32_t v; memcpy( &v, m + o, 4 ); return v; };
  auto u64 = [&]( size_t o ) { uint64_t v; memcpy( &v, m + o, 8 ); return v; };
  uint32_t nq = u32( 20 ), nbits = u32( 24 ), nregs = u32( 28 );
  if ( nregs != 1 || nq > 64 ) throw std::runtime_error( "expected one register and <= 64 qubits" );
  std::vector<uint32_t> xreg;
  size_t off = 104;
  {
    uint64_t len = u64( off + 8 );
    size_t p = off + 16;
    uint32_t name_len = u32( p ), count = u32( p + 4 );
    if ( std::string( (char const*)m + p + 8, name_len ) != "x" || count != 22 ) throw std::runtime_error( "register x" );
    for ( uint32_t i = 0; i < count; ++i ) xreg.push_back( u32( p + 8 + name_len + 4 * i ) & 0x7fffffffu );
    off += 16 + len;
  }
  std::vector<std::pair<size_t, size_t>> sec( 16, { 0, 0 } );
  while ( off < size ) { uint64_t sid = u64( off ), len = u64( off + 8 ); sec.at( sid ) = { off + 16, len }; off += 16 + len; }
  uint8_t const* ops = m + sec[1].first;
  size_t nops = sec[1].second;
  auto stream = [&]( int s ) { return (uint32_t const*)( m + sec[s].first ); };
  uint32_t const *s2 = stream( 2 ), *s3 = stream( 3 ), *s4 = stream( 4 ), *s5 = stream( 5 ), *s6 = stream( 6 ),
                 *s7 = stream( 7 ), *s8 = stream( 8 ), *s9 = stream( 9 );
  size_t n3 = sec[2].second / 4;

  const size_t W = ( MAX_X + 63 ) / 64;
  std::vector<V> live( W, 0 );
  for ( uint64_t s = 0; s < MAX_X; ++s ) live[s / 64] |= 1ull << ( s % 64 );
  std::vector<V> q( size_t( nq ) * W ), b( size_t( nbits ) * W ), cond( W ), tmp( W );
  std::vector<V> stack;

  std::vector<uint8_t> fire( n3, 0 ), c0( n3, 0 ), c1z( n3, 0 ), c2z( n3, 0 ), tafter( n3, 0 ), kind( n3, 0 ), condop( n3, 0 );
  const uint64_t ALLQ = nq == 64 ? ~0ull : ( 1ull << nq ) - 1;
  std::vector<uint64_t> eqm( n3, ALLQ ), cmpm( n3, ALLQ ), t3pos( n3, 0 );
  std::vector<uint32_t> A0( n3 ), A1( n3 ), A2( n3 );
  std::vector<double> rate( n3, 0 );
  uint64_t bad = 0;
  for ( int sd = 0; sd < seeds; ++sd )
  {
    std::mt19937_64 rng( 41000 + sd );
    std::fill( q.begin(), q.end(), 0 );
    std::fill( b.begin(), b.end(), 0 );
    for ( int k = 0; k < 22; ++k )
      for ( uint64_t s = 0; s < MAX_X; ++s )
        if ( ( ( s + 1 ) >> k ) & 1 ) q[size_t( xreg[k] ) * W + s / 64] |= 1ull << ( s % 64 );
    stack.clear();
    size_t i3 = 0, i2 = 0, i1 = 0, ib = 0, ic = 0, depth = 0;
    for ( size_t k = 0; k < nops; ++k )
    {
      uint8_t op = ops[k], cls = op & 0x70;
      bool cnd = op & 0x80;
      V const* top = depth ? &stack[( depth - 1 ) * W] : live.data();
      if ( cnd ) { uint32_t cb = s9[ic++]; V const* B = &b[size_t( cb ) * W]; for ( size_t w = 0; w < W; ++w ) cond[w] = top[w] & B[w]; }
      else std::copy( top, top + W, cond.begin() );
      if ( op == 0x81 ) { if ( stack.size() < ( depth + 1 ) * W ) stack.resize( ( depth + 1 ) * W ); std::copy( cond.begin(), cond.end(), stack.begin() + depth * W ); ++depth; continue; }
      if ( op == 0x01 ) { if ( !depth ) throw std::runtime_error( "pop on empty" ); --depth; continue; }
      uint32_t a0 = 0, a1 = 0, a2 = 0, bit = 0;
      size_t t3 = 0;
      if ( cls == 0x30 ) { t3 = i3; a0 = s2[i3]; a1 = s3[i3]; a2 = s4[i3]; ++i3; }
      else if ( cls == 0x20 ) { a0 = s5[i2]; a1 = s6[i2]; ++i2; }
      else if ( cls == 0x10 ) a0 = s7[i1++];
      else if ( cls == 0x50 ) { a0 = s7[i1++]; bit = s8[ib++]; }
      else if ( cls == 0x40 ) bit = s8[ib++];
      else if ( cls != 0x00 ) throw std::runtime_error( "opcode class" );
      V* Q0 = &q[size_t( a0 ) * W]; V* Q1 = &q[size_t( a1 ) * W]; V* Q2 = &q[size_t( a2 ) * W]; V* Bb = &b[size_t( bit ) * W];
      uint8_t o = op & 0x7f;
      switch ( o )
      {
      case 0x00: case 0x10: case 0x13: case 0x20: break;  // phase only
      case 0x11: for ( size_t w = 0; w < W; ++w ) Q0[w] ^= cond[w]; break;
      case 0x21: for ( size_t w = 0; w < W; ++w ) Q1[w] ^= cond[w] & Q0[w]; break;
      case 0x22: for ( size_t w = 0; w < W; ++w ) { V d = cond[w] & ( Q0[w] ^ Q1[w] ); Q0[w] ^= d; Q1[w] ^= d; } break;
      case 0x30: case 0x31: case 0x32:
      {
        kind[t3] = o; condop[t3] = cnd || depth; t3pos[t3] = k; A0[t3] = a0; A1[t3] = a1; A2[t3] = a2;
        uint64_t ex = 0;
        bool fi = false, z0 = false, z1 = false, z2 = false;
        for ( size_t w = 0; w < W; ++w )
        {
          V c = cond[w];
          ex += __builtin_popcountll( c );
          if ( o == 0x32 ) { tmp[w] = c & Q0[w] & ( Q1[w] ^ Q2[w] ); z2 |= ( c & ~Q2[w] ) != 0; }
          else tmp[w] = c & Q0[w] & Q1[w];
          fi |= tmp[w] != 0;
          z0 |= ( c & ~Q0[w] ) != 0;
          z1 |= ( c & ~Q1[w] ) != 0;
        }
        rate[t3] += double( ex ) / MAX_X / seeds;
        fire[t3] |= fi; c1z[t3] |= z0; c2z[t3] |= z1; c0[t3] |= z2;
        if ( o != 0x32 )
          for ( uint32_t v = 0; v < nq; ++v )
          {
            uint64_t bitv = 1ull << v;
            if ( v == a2 ) { eqm[t3] &= ~bitv; cmpm[t3] &= ~bitv; continue; }
            if ( !( ( eqm[t3] | cmpm[t3] ) & bitv ) ) continue;
            V const* Qv = &q[size_t( v ) * W];
            bool e = true, c = true;
            for ( size_t w = 0; w < W && ( e || c ); ++w )
            {
              V cc = cond[w];
              if ( e && ( cc & ( tmp[w] ^ Qv[w] ) ) ) e = false;
              if ( c && ( cc & ( tmp[w] ^ ~Qv[w] ) ) ) c = false;
            }
            if ( !e ) eqm[t3] &= ~bitv;
            if ( !c ) cmpm[t3] &= ~bitv;
          }
        if ( o == 0x31 )
        {
          bool t1 = false;
          for ( size_t w = 0; w < W; ++w ) { Q2[w] ^= tmp[w]; t1 |= ( cond[w] & Q2[w] ) != 0; }
          tafter[t3] |= t1;
        }
        else if ( o == 0x32 )
          for ( size_t w = 0; w < W; ++w ) { Q1[w] ^= tmp[w]; Q2[w] ^= tmp[w]; }
        break;
      }
      case 0x42: for ( size_t w = 0; w < W; ++w ) Bb[w] ^= cond[w]; break;
      case 0x50:
        for ( size_t w = 0; w < W; ++w ) { V r = rng(); Q0[w] &= ~cond[w]; Bb[w] = ( Bb[w] & ~cond[w] ) | ( r & cond[w] ); }
        break;
      default: throw std::runtime_error( "unhandled opcode " + std::to_string( op ) );
      }
    }
    if ( i3 != n3 || i2 * 4 != sec[5].second || i1 * 4 != sec[7].second || ib * 4 != sec[8].second || ic * 4 != sec[9].second )
      throw std::runtime_error( "operand streams not fully consumed" );
    // self-check: x restored, scratch 0
    std::vector<char> isx( nq, 0 );
    for ( auto v : xreg ) isx[v] = 1;
    std::vector<V> badl( W, 0 );
    for ( uint32_t v = 0; v < nq; ++v )
      if ( !isx[v] ) for ( size_t w = 0; w < W; ++w ) badl[w] |= q[size_t( v ) * W + w];
    for ( int k = 0; k < 22; ++k )
      for ( uint64_t s = 0; s < MAX_X; ++s )
        if ( ( ( q[size_t( xreg[k] ) * W + s / 64] >> ( s % 64 ) ) & 1 ) != ( ( ( s + 1 ) >> k ) & 1 ) ) badl[s / 64] |= 1ull << ( s % 64 );
    for ( size_t w = 0; w < W; ++w ) bad += __builtin_popcountll( badl[w] & live[w] );
    fprintf( stderr, "seed %d done, value-failed lanes so far %llu\n", sd, (unsigned long long)bad );
  }
  FILE* out = fopen( argv[2], "w" );
  if ( !out ) throw std::runtime_error( "cannot open report" );
  double tot = 0, never = 0, drop = 0, eqs = 0, unc = 0;
  uint64_t nnever = 0, ndrop = 0, neq = 0, nunc = 0;
  for ( size_t t = 0; t < n3; ++t )
  {
    tot += rate[t];
    if ( rate[t] == 0 ) continue;
    std::string tag;
    if ( !fire[t] ) { tag = "never-fires"; never += rate[t]; ++nnever; }
    else if ( !c1z[t] || !c2z[t] || ( kind[t] == 0x32 && !c0[t] ) ) { tag = "control-never-0"; drop += rate[t]; ++ndrop; }
    else if ( kind[t] != 0x32 && ( eqm[t] | cmpm[t] ) ) { tag = "AND-equals-wire"; eqs += rate[t]; ++neq; }
    else if ( kind[t] == 0x31 && !tafter[t] ) { tag = "uncompute"; unc += rate[t]; ++nunc; }
    if ( tag.empty() ) continue;
    fprintf( out, "%zu op %llu kind %02x cond %d q%u q%u q%u rate %.6f %s eq %016llx cmp %016llx\n", t, (unsigned long long)t3pos[t], kind[t],
             condop[t], A0[t], A1[t], A2[t], rate[t], tag.c_str(), (unsigned long long)eqm[t], (unsigned long long)cmpm[t] );
  }
  fclose( out );
  printf( "3-qubit ops %zu, mean Toffoli-like executions per shot %.6f, value-failed lanes %llu (seeds %d)\n", n3, tot,
          (unsigned long long)bad, seeds );
  printf( "never fires: %llu ops, %.6f per shot | a control never 0: %llu, %.6f | AND equals a wire: %llu, %.6f | uncompute: %llu, %.6f\n",
          (unsigned long long)nnever, never, (unsigned long long)ndrop, drop, (unsigned long long)neq, eqs, (unsigned long long)nunc, unc );
  return 0;
}
