// v44 (copy of v40c with per-gate execution counts, argv[5] = counts out). v40c: bit-parallel value simulator of a DQI .kmb (own code; values only, phases ignored: the circuit has no H and no
// rotation, so values follow X/CX/CCX/SWAP/conditions/bit ops/HMR exactly). Runs the shots of an input file
// (v40_dqi_inputs.py) 64*W at a time and records, per static CCX/CCZ, what was ever seen when the gate executed:
//   c1 = 1, c1 = 0, c2 = 1, c2 = 0, c1 != c2, c1 == c2, (CCX) target after = 1.
// A gate whose control was never 1 did nothing on every sampled shot; never 0 -> it acted as CX/CZ; controls never
// different -> CX; target after never 1 -> a Toffoli uncompute that HMR + conditioned CZ could replace.
// Self-check per shot: ancillas 0 and syndromes restored at the end (value part of the verifier's value check).
// argv: <dqi.kmb> <inputs.bin> <flags out> [max shots]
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

constexpr int W = 16;  // 1024 shots per pass
using V = uint64_t;

int main( int argc, char** argv )
{
  if ( argc < 4 ) throw std::runtime_error( "argv: <dqi.kmb> <inputs.bin> <flags out> [max shots]" );
  auto map = []( char const* p, size_t& n ) {
    int fd = open( p, O_RDONLY );
    if ( fd < 0 ) throw std::runtime_error( std::string( "cannot open " ) + p );
    struct stat st; fstat( fd, &st ); n = st.st_size;
    return (uint8_t const*)mmap( nullptr, n, PROT_READ, MAP_PRIVATE, fd, 0 );
  };
  size_t size, isz;
  auto* m = map( argv[1], size );
  auto* in = map( argv[2], isz );
  auto u32 = [&]( size_t o ) { uint32_t v; memcpy( &v, m + o, 4 ); return v; };
  auto u64 = [&]( size_t o ) { uint64_t v; memcpy( &v, m + o, 8 ); return v; };
  uint32_t nq = u32( 20 ), nbits = u32( 24 ), nregs = u32( 28 );
  std::vector<std::vector<uint32_t>> Sreg( 70 ), Ereg( 4095 );
  size_t off = 104;
  for ( uint32_t r = 0; r < nregs; ++r )
  {
    uint64_t len = u64( off + 8 );
    size_t p = off + 16;
    uint32_t name_len = u32( p ), count = u32( p + 4 );
    std::string name( (char const*)m + p + 8, name_len );
    int idx = std::stoi( name.substr( 1 ) );
    auto& dst = name[0] == 'S' ? Sreg.at( idx ) : Ereg.at( idx );
    for ( uint32_t i = 0; i < count; ++i ) dst.push_back( u32( p + 8 + name_len + 4 * i ) & 0x7fffffffu );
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
  uint32_t N; memcpy( &N, in, 4 );
  if ( argc > 4 ) N = std::min<uint32_t>( N, std::stoul( argv[4] ) );
  auto const* syn = (uint16_t const*)( in + 4 );
  uint32_t Nfile; memcpy( &Nfile, in, 4 );
  auto const* mb = (uint16_t const*)( in + 4 + 2ull * Nfile * 70 );
  std::vector<uint8_t> flags( n3, 0 );
  std::vector<uint64_t> execs( n3, 0 );  // bit0 exec, 1 c1=1, 2 c1=0, 3 c2=1, 4 c2=0, 5 c1!=c2, 6 c1==c2, 7 t_after=1
  std::vector<V> q( size_t( nq ) * W ), b( size_t( nbits ) * W );
  std::mt19937_64 rng( 40402 );
  uint64_t bad_shots = 0, done = 0;
  std::vector<V> stack;  // W words per level
  for ( uint32_t base = 0; base < N; base += 64 * W )
  {
    uint32_t cnt = std::min<uint32_t>( 64 * W, N - base );
    std::fill( q.begin(), q.end(), 0 );
    std::fill( b.begin(), b.end(), 0 );
    V live[W] = {};
    for ( uint32_t s = 0; s < cnt; ++s ) live[s / 64] |= 1ull << ( s % 64 );
    for ( uint32_t s = 0; s < cnt; ++s )
    {
      int w = s / 64; V bitm = 1ull << ( s % 64 );
      for ( int i = 0; i < 70; ++i )
      {
        uint16_t v = syn[size_t( base + s ) * 70 + i];
        for ( int k = 0; k < 12; ++k ) if ( v >> k & 1 ) q[size_t( Sreg[i][k] ) * W + w] |= bitm;
      }
      for ( int j = 0; j < 4095; ++j )
      {
        uint16_t v = mb[size_t( base + s ) * 4095 + j];
        for ( int k = 0; k < 12; ++k ) if ( v >> k & 1 ) b[size_t( Ereg[j][k] ) * W + w] |= bitm;
      }
    }
    stack.clear();
    size_t i3 = 0, i2 = 0, i1 = 0, ib = 0, ic = 0;
    V cond[W];
    for ( size_t k = 0; k < nops; ++k )
    {
      uint8_t op = ops[k], cls = op & 0x70;
      bool cnd = op & 0x80;
      V const* top = stack.empty() ? live : &stack[stack.size() - W];
      if ( cnd )
      {
        uint32_t cb = s9[ic++];
        for ( int w = 0; w < W; ++w ) cond[w] = top[w] & b[size_t( cb ) * W + w];
      }
      else
        for ( int w = 0; w < W; ++w ) cond[w] = top[w];
      if ( op == 0x81 ) { stack.insert( stack.end(), cond, cond + W ); continue; }
      if ( op == 0x01 ) { stack.resize( stack.size() - W ); continue; }
      uint32_t a0 = 0, a1 = 0, a2 = 0, bit = 0;
      size_t t3 = 0;
      if ( cls == 0x30 ) { t3 = i3; a0 = s2[i3]; a1 = s3[i3]; a2 = s4[i3]; ++i3; }
      else if ( cls == 0x20 ) { a0 = s5[i2]; a1 = s6[i2]; ++i2; }
      else if ( cls == 0x10 ) a0 = s7[i1++];
      else if ( cls == 0x50 ) { a0 = s7[i1++]; bit = s8[ib++]; }
      else if ( cls == 0x40 ) bit = s8[ib++];
      V* Q0 = &q[size_t( a0 ) * W]; V* Q1 = &q[size_t( a1 ) * W]; V* Q2 = &q[size_t( a2 ) * W]; V* Bb = &b[size_t( bit ) * W];
      switch ( op & 0x7f )
      {
      case 0x00: case 0x10: case 0x20: break;
      case 0x11: for ( int w = 0; w < W; ++w ) Q0[w] ^= cond[w]; break;
      case 0x21: for ( int w = 0; w < W; ++w ) Q1[w] ^= cond[w] & Q0[w]; break;
      case 0x22: for ( int w = 0; w < W; ++w ) { V d = cond[w] & ( Q0[w] ^ Q1[w] ); Q0[w] ^= d; Q1[w] ^= d; } break;
      case 0x30: case 0x31:
      {
        uint8_t f = flags[t3];
        { uint64_t e = 0; for ( int w = 0; w < W; ++w ) e += __builtin_popcountll( cond[w] ); execs[t3] += e; }
        for ( int w = 0; w < W; ++w )
        {
          V c = cond[w];
          if ( !c ) continue;
          V x = Q0[w], y = Q1[w];
          f |= 1;
          if ( c & x ) f |= 2;
          if ( c & ~x ) f |= 4;
          if ( c & y ) f |= 8;
          if ( c & ~y ) f |= 16;
          if ( c & ( x ^ y ) ) f |= 32;
          if ( c & ~( x ^ y ) ) f |= 64;
          if ( ( op & 0x7f ) == 0x31 )
          {
            Q2[w] ^= c & x & y;
            if ( c & Q2[w] ) f |= 128;
          }
        }
        flags[t3] = f;
        break;
      }
      case 0x40: for ( int w = 0; w < W; ++w ) Bb[w] &= ~cond[w]; break;
      case 0x41: for ( int w = 0; w < W; ++w ) Bb[w] |= cond[w]; break;
      case 0x42: for ( int w = 0; w < W; ++w ) Bb[w] ^= cond[w]; break;
      case 0x50:
        for ( int w = 0; w < W; ++w ) { V r = rng(); Q0[w] &= ~cond[w]; Bb[w] = ( Bb[w] & ~cond[w] ) | ( r & cond[w] ); }
        break;
      default: throw std::runtime_error( "unhandled opcode " + std::to_string( op ) );
      }
    }
    // self-check: ancillas 0, syndromes restored
    V bad[W] = {};
    std::vector<char> is_syn( nq, 0 );
    for ( auto& r : Sreg ) for ( auto x : r ) is_syn[x] = 1;
    for ( uint32_t i = 0; i < nq; ++i ) if ( !is_syn[i] ) for ( int w = 0; w < W; ++w ) bad[w] |= q[size_t( i ) * W + w];
    for ( uint32_t s = 0; s < cnt; ++s )
    {
      int w = s / 64; V bitm = 1ull << ( s % 64 );
      for ( int i = 0; i < 70; ++i )
      {
        uint16_t v = syn[size_t( base + s ) * 70 + i], got = 0;
        for ( int k = 0; k < 12; ++k ) if ( q[size_t( Sreg[i][k] ) * W + w] & bitm ) got |= 1 << k;
        if ( got != v ) bad[w] |= bitm;
      }
    }
    for ( int w = 0; w < W; ++w ) bad_shots += __builtin_popcountll( bad[w] & live[w] );
    done += cnt;
    fprintf( stderr, "shots %llu, value-failed so far %llu\n", (unsigned long long)done, (unsigned long long)bad_shots );
  }
  FILE* f = fopen( argv[3], "wb" ); fwrite( flags.data(), 1, flags.size(), f ); fclose( f );
  if ( argc > 5 ) { FILE* g = fopen( argv[5], "wb" ); fwrite( execs.data(), 8, execs.size(), g ); fclose( g ); }
  uint64_t ex = 0, c1never1 = 0, c1never0 = 0, eq = 0, compl_ = 0, unc = 0, ccx = 0;
  for ( size_t t = 0; t < n3; ++t )
  {
    uint8_t g = flags[t];
    if ( !( g & 1 ) ) continue;
    ++ex;
    if ( !( g & 2 ) || !( g & 8 ) ) ++c1never1;
    else if ( !( g & 4 ) || !( g & 16 ) ) ++c1never0;
    else if ( !( g & 32 ) ) ++eq;
    else if ( !( g & 64 ) ) ++compl_;
  }
  // uncompute candidates are counted only for CCX: re-read opcodes to know which 3-qubit ops are CCX
  size_t t3 = 0;
  for ( size_t k = 0; k < nops; ++k )
    if ( ( ops[k] & 0x70 ) == 0x30 )
    {
      if ( ( ops[k] & 0x7f ) == 0x31 ) { ++ccx; uint8_t g = flags[t3]; if ( ( g & 1 ) && !( g & 128 ) && ( g & 2 ) && ( g & 8 ) && ( g & 4 ) && ( g & 16 ) ) ++unc; }
      ++t3;
    }
  printf( "shots %llu value-failed %llu | 3-qubit ops %zu (CCX %llu), executed %llu\n", (unsigned long long)done,
          (unsigned long long)bad_shots, n3, (unsigned long long)ccx, (unsigned long long)ex );
  printf( "never-1 control %llu | never-0 control %llu | controls never differ %llu | never equal %llu | CCX target-after never 1 %llu\n",
          (unsigned long long)c1never1, (unsigned long long)c1never0, (unsigned long long)eq, (unsigned long long)compl_, (unsigned long long)unc );
  return 0;
}
