// v41: whole-file search for shareable Toffoli products in a DQI .kmb (read-only mmap; own code).
// Idea (public notebook "QCC Phase Checks and Shorter XOR Networks", applied there to two spans only): if an
// unconditioned CCX at op j computes the same product p = a*b (as an exact XOR-AND form) as an earlier unconditioned
// CCX at op i, pull j's target back through the ops between them. Through an unconditioned CX(c->t), c in D flips t's
// membership; an unconditioned SWAP swaps memberships; any op that reads a D wire nonlinearly (Toffoli control, a
// conditioned CX/SWAP control, HMR, Z/CZ/CCZ) blocks. If the walk reaches i with D disjoint from i's controls and
// target, gate j can be deleted: CX(t_i -> d) for d in D before and after gate i gives every d exactly p.
// Pass 1: symbolic forms (128-bit Zobrist over inputs, HMR outcomes and memoised AND atoms; same as v40_dqi_scan.cpp)
// and the pairs (nearest earlier CCX with the same product). Pass 2: the backward walk for each pair.
// argv: <dqi.kmb> <pairs out (text)> [max walk ops]
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <fcntl.h>
#include <map>
#include <random>
#include <stdexcept>
#include <string>
#include <sys/mman.h>
#include <sys/stat.h>
#include <unistd.h>
#include <unordered_map>
#include <vector>

struct H
{
  uint64_t a = 0, b = 0;
  bool operator==( H const& o ) const { return a == o.a && b == o.b; }
  bool operator!=( H const& o ) const { return !( *this == o ); }
  H operator^( H const& o ) const { return { a ^ o.a, b ^ o.b }; }
  H& operator^=( H const& o ) { a ^= o.a; b ^= o.b; return *this; }
  bool zero() const { return a == 0 && b == 0; }
};
struct HH { size_t operator()( H const& h ) const { return h.a ^ ( h.b * 0x9E3779B97F4A7C15ull ); } };
struct PairHash { size_t operator()( std::pair<H, H> const& p ) const { return p.first.a * 0x9E3779B97F4A7C15ull ^ p.second.b; } };
struct PairEq { bool operator()( std::pair<H, H> const& x, std::pair<H, H> const& y ) const { return x.first == y.first && x.second == y.second; } };

static std::mt19937_64 rng( 20261224 );
static H fresh() { return { rng(), rng() }; }
static H ONE;
static std::unordered_map<std::pair<H, H>, H, PairHash, PairEq>* and_memo;
static bool lt( H const& x, H const& y ) { return x.a < y.a || ( x.a == y.a && x.b < y.b ); }
static H AND( H x, H y )
{
  if ( x.zero() || y.zero() ) return {};
  if ( x == ONE ) return y;
  if ( y == ONE ) return x;
  if ( x == y ) return x;
  if ( ( x ^ y ) == ONE ) return {};
  if ( lt( y, x ) ) std::swap( x, y );
  auto it = and_memo->find( { x, y } );
  if ( it != and_memo->end() ) return it->second;
  H g = fresh();
  and_memo->emplace( std::make_pair( x, y ), g );
  return g;
}

struct Site
{
  uint64_t k, c3, c2, c1, cb, cc;  // op index and stream counters before the op
  uint32_t depth, a0, a1, t;
};

int main( int argc, char** argv )
{
  if ( argc < 3 ) throw std::runtime_error( "argv: <dqi.kmb> <pairs out> [max walk ops]" );
  uint64_t max_walk = argc > 3 ? std::stoull( argv[3] ) : 5000000ull;
  ONE = fresh();
  int fd = open( argv[1], O_RDONLY );
  if ( fd < 0 ) throw std::runtime_error( "cannot open kmb" );
  struct stat st; fstat( fd, &st );
  size_t size = st.st_size;
  auto* m = (uint8_t const*)mmap( nullptr, size, PROT_READ, MAP_PRIVATE, fd, 0 );
  static const uint8_t MAGIC[16] = { 0xd7, 0x50, 0xc7, 0xd5, 0xc3, 0x29, 0xd3, 0x26, 0xe3, 0xcc, 0x9f, 0x68, 0x34, 0xf2, 0xb8, 0xbf };
  if ( memcmp( m, MAGIC, 16 ) ) throw std::runtime_error( "bad magic" );
  auto u32 = [&]( size_t o ) { uint32_t v; memcpy( &v, m + o, 4 ); return v; };
  auto u64 = [&]( size_t o ) { uint64_t v; memcpy( &v, m + o, 8 ); return v; };
  uint32_t nq = u32( 20 ), nbits = u32( 24 ), nregs = u32( 28 );
  std::vector<H> q( nq ), b( nbits );
  size_t off = 104;
  for ( uint32_t r = 0; r < nregs; ++r )
  {
    uint64_t len = u64( off + 8 );
    size_t p = off + 16;
    uint32_t name_len = u32( p ), count = u32( p + 4 );
    std::string name( (char const*)m + p + 8, name_len );
    size_t ids = p + 8 + name_len;
    for ( uint32_t i = 0; i < count; ++i )
    {
      uint32_t id = u32( ids + 4 * i );
      bool isq = id & 0x80000000u;
      id &= 0x7fffffffu;
      if ( name[0] == 'S' && isq ) q[id] = fresh();
      else if ( name[0] == 'E' && !isq ) b[id] = fresh();
      else throw std::runtime_error( "unexpected register " + name );
    }
    off += 16 + len;
  }
  std::vector<std::pair<size_t, size_t>> sec( 16, { 0, 0 } );
  while ( off < size )
  {
    uint64_t sid = u64( off ), len = u64( off + 8 );
    if ( sid >= 16 ) throw std::runtime_error( "section id" );
    sec[sid] = { off + 16, len };
    off += 16 + len;
  }
  uint8_t const* ops = m + sec[1].first;
  size_t nops = sec[1].second;
  auto stream = [&]( int s ) { return (uint32_t const*)( m + sec[s].first ); };
  uint32_t const *s2 = stream( 2 ), *s3 = stream( 3 ), *s4 = stream( 4 ), *s5 = stream( 5 ), *s6 = stream( 6 ),
                 *s7 = stream( 7 ), *s8 = stream( 8 ), *s9 = stream( 9 );

  // ---------------- pass 1 ----------------
  and_memo = new std::unordered_map<std::pair<H, H>, H, PairHash, PairEq>();
  std::unordered_map<H, Site, HH> last;  // product form -> latest unconditioned CCX site
  std::vector<std::pair<Site, Site>> pairs;
  uint64_t ccx_known = 0, ccx_other = 0, in_wire = 0, in_pair = 0, in_wire_c = 0, in_pair_c = 0;
  std::unordered_map<H, uint32_t, HH> wire_of;  // current wire forms (rebuilt at each CCX)
  {
    size_t i3 = 0, i2 = 0, i1 = 0, ib = 0, ic = 0;
    std::vector<H> cond_stack;
    for ( size_t k = 0; k < nops; ++k )
    {
      Site here{ k, i3, i2, i1, ib, ic, (uint32_t)cond_stack.size(), 0, 0, 0 };
      uint8_t op = ops[k], cls = op & 0x70;
      bool cnd = op & 0x80;
      H own = ONE;
      if ( cnd ) own = b[s9[ic++]];
      if ( op == 0x81 ) { cond_stack.push_back( AND( cond_stack.empty() ? ONE : cond_stack.back(), own ) ); continue; }
      if ( op == 0x01 ) { cond_stack.pop_back(); continue; }
      H cond = AND( cond_stack.empty() ? ONE : cond_stack.back(), own );
      uint32_t a0 = 0, a1 = 0, a2 = 0, bit = 0;
      if ( cls == 0x30 ) { a0 = s2[i3]; a1 = s3[i3]; a2 = s4[i3]; ++i3; }
      else if ( cls == 0x20 ) { a0 = s5[i2]; a1 = s6[i2]; ++i2; }
      else if ( cls == 0x10 ) { a0 = s7[i1++]; }
      else if ( cls == 0x50 ) { a0 = s7[i1++]; bit = s8[ib++]; }
      else if ( cls == 0x40 ) { bit = s8[ib++]; }
      else if ( cls != 0x00 ) throw std::runtime_error( "unknown opcode class" );
      if ( cond.zero() ) continue;
      switch ( op & 0x7f )
      {
      case 0x00: case 0x10: case 0x20: case 0x30: break;
      case 0x11: q[a0] ^= cond; break;
      case 0x21: q[a1] ^= AND( cond, q[a0] ); break;
      case 0x22: { H d = AND( cond, q[a0] ^ q[a1] ); q[a0] ^= d; q[a1] ^= d; break; }
      case 0x31:
      {
        H g = AND( q[a0], q[a1] );
        if ( !g.zero() && g != ONE && g != q[a0] && g != q[a1] )
        {
          // is the product already held by one wire, or by the XOR of two wires (constant 1 allowed), target excluded?
          wire_of.clear();
          for ( uint32_t w = 0; w < nq; ++w ) if ( w != a2 && !q[w].zero() ) wire_of.emplace( q[w], w );
          bool one = wire_of.count( g ) || wire_of.count( g ^ ONE ), two = false;
          if ( !one )
            for ( uint32_t w = 0; w < nq && !two; ++w )
              if ( w != a2 && !q[w].zero() )
              {
                auto it = wire_of.find( g ^ q[w] );
                auto jt = wire_of.find( g ^ q[w] ^ ONE );
                two = ( it != wire_of.end() && it->second != w ) || ( jt != wire_of.end() && jt->second != w );
              }
          if ( cond == ONE ) { in_wire += one; in_pair += two; }
          else { in_wire_c += one; in_pair_c += two; }
        }
        if ( cond == ONE && !g.zero() && g != ONE && g != q[a0] && g != q[a1] )
        {
          ++ccx_known;
          here.a0 = a0; here.a1 = a1; here.t = a2;
          auto it = last.find( g );
          if ( it != last.end() ) { pairs.push_back( { it->second, here } ); it->second = here; }
          else last.emplace( g, here );
        }
        else ++ccx_other;
        q[a2] ^= AND( cond, g );
        break;
      }
      case 0x40: b[bit] ^= AND( cond, b[bit] ); break;
      case 0x41: b[bit] ^= AND( cond, b[bit] ^ ONE ); break;
      case 0x42: b[bit] ^= cond; break;
      case 0x50: { H o = fresh(); q[a0] ^= AND( cond, q[a0] ); b[bit] ^= AND( cond, b[bit] ^ o ); break; }
      default: throw std::runtime_error( "unhandled opcode " + std::to_string( op ) );
      }
    }
  }
  fprintf( stderr, "pass 1: CCX cond=1 %llu, other CCX %llu, and atoms %zu, distinct products %zu, repeat pairs %zu\n",
           (unsigned long long)ccx_known, (unsigned long long)ccx_other, and_memo->size(), last.size(), pairs.size() );
  fprintf( stderr, "pass 1: product already in one wire: cond=1 %llu, cond=? %llu | in XOR of two wires: cond=1 %llu, cond=? %llu\n",
           (unsigned long long)in_wire, (unsigned long long)in_wire_c, (unsigned long long)in_pair, (unsigned long long)in_pair_c );
  delete and_memo;
  last.clear();

  // ---------------- pass 2 ----------------
  std::map<std::string, uint64_t> why;
  std::map<uint64_t, uint64_t> dsize;
  FILE* out = fopen( argv[2], "w" );
  if ( !out ) throw std::runtime_error( "cannot open pairs out" );
  uint64_t ok = 0;
  std::vector<char> inD( nq, 0 );
  std::vector<uint32_t> Dlist;
  for ( auto const& [si, sj] : pairs )
  {
    if ( sj.k - si.k > max_walk ) { ++why["too far"]; continue; }
    std::fill( inD.begin(), inD.end(), 0 );
    inD[sj.t] = 1;
    size_t i3 = sj.c3, i2 = sj.c2, i1 = sj.c1, ib = sj.cb, ic = sj.cc;
    int64_t depth = sj.depth;
    std::string fail;
    for ( size_t k = sj.k; k-- > si.k + 1; )
    {
      uint8_t op = ops[k], cls = op & 0x70;
      if ( op & 0x80 ) --ic;
      if ( op == 0x81 ) { --depth; continue; }  // walking backward over a push leaves the block
      if ( op == 0x01 ) { ++depth; continue; }
      bool cnd = ( op & 0x80 ) || depth > 0;
      uint32_t a0 = 0, a1 = 0, a2 = 0;
      if ( cls == 0x30 ) { --i3; a0 = s2[i3]; a1 = s3[i3]; a2 = s4[i3]; }
      else if ( cls == 0x20 ) { --i2; a0 = s5[i2]; a1 = s6[i2]; }
      else if ( cls == 0x10 ) { --i1; a0 = s7[i1]; }
      else if ( cls == 0x50 ) { --i1; --ib; a0 = s7[i1]; }
      else if ( cls == 0x40 ) { --ib; }
      switch ( op & 0x7f )
      {
      case 0x00: case 0x40: case 0x41: case 0x42: case 0x11: break;
      case 0x10: if ( inD[a0] ) fail = "Z on D"; break;
      case 0x20: if ( inD[a0] || inD[a1] ) fail = "CZ on D"; break;
      case 0x30: if ( inD[a0] || inD[a1] || inD[a2] ) fail = "CCZ on D"; break;
      case 0x31: if ( inD[a0] || inD[a1] ) fail = "Toffoli control in D"; break;
      case 0x50: if ( inD[a0] ) fail = "HMR on D"; break;
      case 0x21:
        if ( inD[a0] ) { if ( cnd ) fail = "conditioned CX control in D"; else inD[a1] ^= 1; }
        break;
      case 0x22:
        if ( inD[a0] != inD[a1] ) { if ( cnd ) fail = "conditioned SWAP"; else std::swap( inD[a0], inD[a1] ); }
        break;
      default: throw std::runtime_error( "unhandled opcode in walk " + std::to_string( op ) );
      }
      if ( !fail.empty() ) break;
    }
    if ( fail.empty() )
    {
      if ( i3 != si.c3 + 1 ) throw std::runtime_error( "walk counter mismatch" );
      if ( inD[si.a0] || inD[si.a1] ) fail = "D meets first controls";
      else if ( inD[si.t] ) fail = "D holds first target";
    }
    if ( !fail.empty() ) { ++why[fail]; continue; }
    Dlist.clear();
    for ( uint32_t w = 0; w < nq; ++w ) if ( inD[w] ) Dlist.push_back( w );
    if ( Dlist.empty() ) { ++why["D empty"]; continue; }
    ++ok;
    ++dsize[Dlist.size()];
    fprintf( out, "%llu %llu %u %zu", (unsigned long long)si.k, (unsigned long long)sj.k, si.t, Dlist.size() );
    for ( auto w : Dlist ) fprintf( out, " %u", w );
    fprintf( out, "\n" );
  }
  fclose( out );
  printf( "CCX cond=1 %llu | repeat pairs %zu | movable %llu\n", (unsigned long long)ccx_known, pairs.size(), (unsigned long long)ok );
  for ( auto& [k, v] : why ) printf( "  blocked: %s %llu\n", k.c_str(), (unsigned long long)v );
  printf( "  |D| histogram:" );
  for ( auto& [k, v] : dsize ) printf( " %llu:%llu", (unsigned long long)k, (unsigned long long)v );
  printf( "\n" );
  return 0;
}
