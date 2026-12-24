// v40c: static Toffoli redundancy scan of a DQI .kmb (read-only mmap; own code).
// The DQI circuit has no H and no rotation, so every qubit and bit is an exact XOR-AND function of the inputs
// (syndrome qubits S*, classical MBUC bits E*) and of HMR outcomes. Each value is tracked as a 128-bit Zobrist hash of
// its GF(2) form over atoms (inputs, HMR outcomes, memoised AND atoms keyed by the unordered pair of operand hashes);
// constant 1 is its own random value. Equal hashes = equal forms (collision ~2^-128).
// Per CCX/CCZ (unconditioned, or under a condition that folds to 1) it classifies:
//   ctrl0 (a control is constant 0: the gate does nothing), ctrl1 (constant 1: CX/CZ), eq (equal controls),
//   compl (complementary controls: does nothing), uncompute (CCX whose target holds exactly the AND before the gate,
//   so it ends in 0: HMR + conditioned CZ does the same with no Toffoli), and the same under unknown conditions.
// Self-check at the end: every ancilla qubit must hash to 0 and every syndrome qubit to its input atom.
// Optional: writes the op indices of uncompute CCX to <out.idx> (u64 little endian).
// argv: <dqi.kmb> [out.idx]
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
#include <unordered_map>
#include <vector>

struct H
{
  uint64_t a = 0, b = 0;
  bool operator==( H const& o ) const { return a == o.a && b == o.b; }
  bool operator!=( H const& o ) const { return !( *this == o ); }
  H operator^( H const& o ) const { return { a ^ o.a, b ^ o.b }; }
  H& operator^=( H const& o )
  {
    a ^= o.a;
    b ^= o.b;
    return *this;
  }
  bool zero() const { return a == 0 && b == 0; }
};
struct PairHash
{
  size_t operator()( std::pair<H, H> const& p ) const { return p.first.a * 0x9E3779B97F4A7C15ull ^ p.second.b; }
};
struct PairEq
{
  bool operator()( std::pair<H, H> const& x, std::pair<H, H> const& y ) const { return x.first == y.first && x.second == y.second; }
};

static std::mt19937_64 rng( 20261224 );
static H fresh() { return { rng(), rng() }; }
static H ONE;
static std::unordered_map<std::pair<H, H>, H, PairHash, PairEq> and_memo;

static bool lt( H const& x, H const& y ) { return x.a < y.a || ( x.a == y.a && x.b < y.b ); }

static H AND( H x, H y )
{
  if ( x.zero() || y.zero() ) return {};
  if ( x == ONE ) return y;
  if ( y == ONE ) return x;
  if ( x == y ) return x;
  if ( ( x ^ y ) == ONE ) return {};
  if ( lt( y, x ) ) std::swap( x, y );
  auto it = and_memo.find( { x, y } );
  if ( it != and_memo.end() ) return it->second;
  H g = fresh();
  and_memo.emplace( std::make_pair( x, y ), g );
  return g;
}

int main( int argc, char** argv )
{
  if ( argc < 2 ) throw std::runtime_error( "argv: <dqi.kmb> [out.idx]" );
  ONE = fresh();
  int fd = open( argv[1], O_RDONLY );
  if ( fd < 0 ) throw std::runtime_error( "cannot open kmb" );
  struct stat st;
  fstat( fd, &st );
  size_t size = st.st_size;
  auto* m = (uint8_t const*)mmap( nullptr, size, PROT_READ, MAP_PRIVATE, fd, 0 );
  static const uint8_t MAGIC[16] = { 0xd7, 0x50, 0xc7, 0xd5, 0xc3, 0x29, 0xd3, 0x26, 0xe3, 0xcc, 0x9f, 0x68, 0x34, 0xf2, 0xb8, 0xbf };
  if ( memcmp( m, MAGIC, 16 ) ) throw std::runtime_error( "bad magic" );
  auto u32 = [&]( size_t o ) { uint32_t v; memcpy( &v, m + o, 4 ); return v; };
  auto u64 = [&]( size_t o ) { uint64_t v; memcpy( &v, m + o, 8 ); return v; };
  uint32_t nq = u32( 20 ), nbits = u32( 24 ), nregs = u32( 28 );
  std::vector<H> q( nq ), b( nbits );
  std::vector<char> is_syn( nq, 0 );
  std::vector<H> syn_atom( nq );
  size_t off = 104;
  uint32_t n_syn = 0, n_e = 0;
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
      if ( name[0] == 'S' && isq ) { is_syn[id] = 1; q[id] = syn_atom[id] = fresh(); ++n_syn; }
      else if ( name[0] == 'E' && !isq ) { b[id] = fresh(); ++n_e; }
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
  size_t i3 = 0, i2 = 0, i1 = 0, ib = 0, ic = 0;
  std::vector<H> cond_stack;  // folded product of the pushed conditions
  FILE* idx = argc > 2 ? fopen( argv[2], "wb" ) : nullptr;

  struct Cls { uint64_t total = 0, ctrl0 = 0, ctrl1 = 0, eq = 0, compl_ = 0, uncompute = 0, fresh_target = 0; };
  Cls ccx_u, ccx_c, ccz_u, ccz_c;  // u: condition folds to 1; c: unknown condition
  uint64_t skipped_false = 0, toff_skipped_false = 0;

  auto classify = [&]( Cls& c, H x, H y ) {
    ++c.total;
    if ( x.zero() || y.zero() ) ++c.ctrl0;
    else if ( x == ONE || y == ONE ) ++c.ctrl1;
    else if ( x == y ) ++c.eq;
    else if ( ( x ^ y ) == ONE ) ++c.compl_;
  };

  for ( size_t k = 0; k < nops; ++k )
  {
    uint8_t op = ops[k];
    uint8_t cls = op & 0x70;
    bool cnd = op & 0x80;
    H own = ONE;
    if ( cnd ) own = b[s9[ic++]];
    if ( op == 0x81 ) { cond_stack.push_back( AND( cond_stack.empty() ? ONE : cond_stack.back(), own ) ); continue; }
    if ( op == 0x01 ) { if ( cond_stack.empty() ) throw std::runtime_error( "pop on empty" ); cond_stack.pop_back(); continue; }
    H cond = AND( cond_stack.empty() ? ONE : cond_stack.back(), own );
    // operands
    uint32_t a0 = 0, a1 = 0, a2 = 0, bit = 0;
    if ( cls == 0x30 ) { a0 = s2[i3]; a1 = s3[i3]; a2 = s4[i3]; ++i3; }
    else if ( cls == 0x20 ) { a0 = s5[i2]; a1 = s6[i2]; ++i2; }
    else if ( cls == 0x10 ) { a0 = s7[i1++]; }
    else if ( cls == 0x50 ) { a0 = s7[i1++]; bit = s8[ib++]; }
    else if ( cls == 0x40 ) { bit = s8[ib++]; }
    else if ( cls == 0x00 ) { /* NEG */ }
    else throw std::runtime_error( "unknown opcode class" );
    if ( cond.zero() ) { ++skipped_false; if ( cls == 0x30 ) ++toff_skipped_false; continue; }
    bool known = cond == ONE;
    switch ( op & 0x7f )
    {
    case 0x00: case 0x10: case 0x20: break;  // NEG, Z, CZ: phase only
    case 0x11: q[a0] ^= cond; break;          // X (if c): t ^= c
    case 0x21: q[a1] ^= AND( cond, q[a0] ); break;
    case 0x22:
    {
      H d = AND( cond, q[a0] ^ q[a1] );
      q[a0] ^= d;
      q[a1] ^= d;
      break;
    }
    case 0x30: classify( known ? ccz_u : ccz_c, q[a0], q[a1] ); break;
    case 0x31:
    {
      Cls& c = known ? ccx_u : ccx_c;
      classify( c, q[a0], q[a1] );
      H g = AND( q[a0], q[a1] );
      H inc = AND( cond, g );
      if ( q[a2].zero() ) ++c.fresh_target;
      if ( !g.zero() && q[a2] == inc )
      {
        ++c.uncompute;
        if ( idx && known ) fwrite( &k, 8, 1, idx );
      }
      q[a2] ^= inc;
      break;
    }
    case 0x40: b[bit] ^= AND( cond, b[bit] ); break;              // store 0 if c: b ^= c*b
    case 0x41: b[bit] ^= AND( cond, b[bit] ^ ONE ); break;        // store 1 if c: b ^= c*(b+1)
    case 0x42: b[bit] ^= cond; break;
    case 0x50:
    {
      H o = fresh();                                              // reset q and write a fresh outcome, if c
      q[a0] ^= AND( cond, q[a0] );
      b[bit] ^= AND( cond, b[bit] ^ o );
      break;
    }
    default: throw std::runtime_error( "unhandled opcode " + std::to_string( op ) );
    }
  }
  if ( i3 * 4 != sec[2].second || i2 * 4 != sec[5].second || i1 * 4 != sec[7].second || ib * 4 != sec[8].second || ic * 4 != sec[9].second )
    throw std::runtime_error( "operand streams not fully consumed" );
  uint64_t bad_anc = 0, bad_syn = 0;
  for ( uint32_t i = 0; i < nq; ++i )
  {
    if ( is_syn[i] ) bad_syn += q[i] != syn_atom[i];
    else bad_anc += !q[i].zero();
  }
  if ( idx ) fclose( idx );
  auto pr = [&]( char const* name, Cls const& c ) {
    printf( "%s total %llu ctrl0 %llu ctrl1 %llu eq %llu compl %llu uncompute %llu fresh_target %llu\n", name,
            (unsigned long long)c.total, (unsigned long long)c.ctrl0, (unsigned long long)c.ctrl1, (unsigned long long)c.eq,
            (unsigned long long)c.compl_, (unsigned long long)c.uncompute, (unsigned long long)c.fresh_target );
  };
  printf( "nq %u nbits %u ops %zu syndrome qubits %u E bits %u and_atoms %zu\n", nq, nbits, nops, n_syn, n_e, and_memo.size() );
  pr( "CCX cond=1  ", ccx_u );
  pr( "CCX cond=?  ", ccx_c );
  pr( "CCZ cond=1  ", ccz_u );
  pr( "CCZ cond=?  ", ccz_c );
  printf( "ops skipped (condition folds to 0) %llu, of them 3-qubit %llu\n", (unsigned long long)skipped_false, (unsigned long long)toff_skipped_false );
  printf( "self-check: ancillas not 0 at end %llu, syndrome qubits not restored %llu\n", (unsigned long long)bad_anc, (unsigned long long)bad_syn );
  return 0;
}
