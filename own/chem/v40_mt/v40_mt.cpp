// v40 step 4: mockturtle passes on one chemistry loader XAG (format of own/chem/v40_xag_io.py).
// Stages, in the brief's order, each on the previous stage's network:
//   s1 xag_constant_fanin_optimization, s2 xag_dont_cares_optimization (full-space SDC),
//   s3 resubstitution_minmc_withDC (window SDC, XOR free), s4 cut_rewriting with xag_minmc_resynthesis and mc_cost
//   (use_dont_cares), s5 sim_resubstitution on a dont_care_view whose EXCDC network is "not a care pattern"
//   (external don't cares; simulation patterns = the care patterns).
// Prints AND/XOR counts per stage and writes each stage's network to <out prefix>.s<i>.net.
// argv: <xag> <pat> <out prefix>
#include <mockturtle/algorithms/cleanup.hpp>
#include <mockturtle/algorithms/cut_rewriting.hpp>
#include <mockturtle/algorithms/node_resynthesis/xag_minmc2.hpp>
#include <mockturtle/algorithms/sim_resub.hpp>
#include <mockturtle/algorithms/xag_optimization.hpp>
#include <mockturtle/algorithms/xag_resub_withDC.hpp>
#include <mockturtle/networks/xag.hpp>
#include <mockturtle/utils/cost_functions.hpp>
#include <mockturtle/views/depth_view.hpp>
#include <mockturtle/views/dont_care_view.hpp>
#include <mockturtle/views/fanout_view.hpp>
#include <kitty/partial_truth_table.hpp>
#include <kitty/constructors.hpp>
#include <fstream>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

using namespace mockturtle;
using sig = xag_network::signal;

static sig xor_all( xag_network& x, std::vector<sig> const& a, bool c )
{
  sig r = x.get_constant( false );
  for ( auto const& s : a )
    r = x.create_xor( r, s );
  return c ? !r : r;
}

static xag_network read_xag( std::string const& path, uint32_t npi )
{
  xag_network x;
  std::vector<sig> atom;
  for ( uint32_t i = 0; i < npi; ++i )
    atom.push_back( x.create_pi() );
  std::ifstream in( path );
  if ( !in )
    throw std::runtime_error( "cannot open " + path );
  std::string line;
  auto form = [&]( std::istringstream& ss ) {
    int c, n;
    ss >> c >> n;
    std::vector<sig> v;
    for ( int i = 0; i < n; ++i )
    {
      uint32_t id;
      ss >> id;
      if ( id >= atom.size() )
        throw std::runtime_error( "forward reference" );
      v.push_back( atom[id] );
    }
    return xor_all( x, v, c != 0 );
  };
  while ( std::getline( in, line ) )
  {
    std::istringstream ss( line );
    std::string t;
    ss >> t;
    if ( t == "A" )
    {
      sig a = form( ss ), b = form( ss );
      atom.push_back( x.create_and( a, b ) );
    }
    else if ( t == "O" )
      x.create_po( form( ss ) );
    else
      throw std::runtime_error( "bad line " + line );
  }
  return x;
}

static std::pair<uint32_t, uint32_t> counts( xag_network const& x )
{
  uint32_t a = 0, o = 0;
  x.foreach_gate( [&]( auto const& n ) { x.is_and( n ) ? ++a : ++o; } );
  return { a, o };
}

static void dump( xag_network const& x, std::string const& path )
{
  std::ofstream out( path );
  topo_view<xag_network> t{ x };
  t.foreach_gate( [&]( auto const& n ) {
    std::vector<sig> f;
    x.foreach_fanin( n, [&]( auto const& s ) { f.push_back( s ); } );
    out << "N " << x.node_to_index( n ) << ( x.is_and( n ) ? " AND " : " XOR " )
        << x.node_to_index( x.get_node( f[0] ) ) << " " << x.is_complemented( f[0] ) << " "
        << x.node_to_index( x.get_node( f[1] ) ) << " " << x.is_complemented( f[1] ) << "\n";
  } );
  x.foreach_po( [&]( auto const& s ) { out << "P " << x.node_to_index( x.get_node( s ) ) << " " << x.is_complemented( s ) << "\n"; } );
}

// EXCDC network: 1 on every input that is not one of the care patterns (a mux tree over the inputs, shared by hashing).
static xag_network build_excdc( std::vector<std::vector<bool>> const& pats, uint32_t npi )
{
  xag_network c;
  std::vector<sig> pi;
  for ( uint32_t i = 0; i < npi; ++i )
    pi.push_back( c.create_pi() );
  std::function<sig( std::vector<uint32_t> const&, uint32_t )> rec = [&]( std::vector<uint32_t> const& s, uint32_t v ) -> sig {
    if ( s.empty() )
      return c.get_constant( false );
    if ( v == npi )
      return c.get_constant( true );
    std::vector<uint32_t> s0, s1;
    for ( auto p : s )
      ( pats[p][v] ? s1 : s0 ).push_back( p );
    sig f0 = rec( s0, v + 1 ), f1 = rec( s1, v + 1 );
    return c.create_or( c.create_and( pi[v], f1 ), c.create_and( !pi[v], f0 ) );
  };
  std::vector<uint32_t> all( pats.size() );
  for ( uint32_t i = 0; i < all.size(); ++i )
    all[i] = i;
  c.create_po( !rec( all, 0 ) );
  return c;
}

int main( int argc, char** argv )
{
  if ( argc != 4 )
    throw std::runtime_error( "argv: <xag> <pat> <out prefix>" );
  uint32_t const npi = 46;
  std::string const pre = argv[3];
  xag_network x = read_xag( argv[1], npi );
  x = cleanup_dangling( x );
  auto report = [&]( char const* s, xag_network const& n ) {
    auto [a, o] = counts( n );
    std::cout << s << " ands " << a << " xors " << o << std::endl;
    dump( n, pre + "." + s + ".net" );
  };
  report( "s0", x );

  x = cleanup_dangling( xag_constant_fanin_optimization( x ) );
  report( "s1", x );

  x = cleanup_dangling( xag_dont_cares_optimization( x ) );
  report( "s2", x );

  {
    resubstitution_params ps;
    ps.max_pis = 8u;
    ps.max_inserts = 1u;
    ps.use_dont_cares = true;
    depth_view d{ x };
    fanout_view f{ d };
    resubstitution_minmc_withDC( f, ps );
    x = cleanup_dangling( x );
  }
  report( "s3", x );

  {
    cut_rewriting_params ps;
    ps.cut_enumeration_ps.cut_size = 6;
    ps.use_dont_cares = true;
    future::xag_minmc_resynthesis<xag_network> resyn;
    x = cleanup_dangling( cut_rewriting<xag_network, future::xag_minmc_resynthesis<xag_network>, mc_cost<xag_network>>( x, resyn, ps ) );
  }
  report( "s4", x );

  {
    // care patterns: the pattern file has one hex line per PI; the 2 padding patterns are removed as EXCDC
    partial_simulator sim0( argv[2] );
    auto const& tts = sim0.get_patterns();
    if ( tts.size() != npi )
      throw std::runtime_error( "pattern file must have one line per PI" );
    std::vector<std::vector<bool>> pats;
    for ( uint32_t p = 0; p < tts[0].num_bits(); ++p )
    {
      std::vector<bool> v( npi );
      for ( uint32_t i = 0; i < npi; ++i )
        v[i] = kitty::get_bit( tts[i], p );
      pats.push_back( v );
    }
    // the padding patterns are all-zero inputs; keep them only if they are care patterns (k = 0 forward, a = 0)
    std::vector<std::vector<bool>> care( pats.begin(), pats.end() - 2 );
    xag_network excdc = build_excdc( care, npi );
    std::cout << "excdc gates " << excdc.num_gates() << std::endl;
    dont_care_view<xag_network> dcv( x, excdc );
    resubstitution_params ps;
    ps.pattern_filename = argv[2];
    ps.max_inserts = 1u;
    ps.max_divisors = 150u;
    resubstitution_stats st;
    sim_resubstitution( dcv, ps, &st );
    x = cleanup_dangling( static_cast<xag_network&>( dcv ) );
  }
  report( "s5", x );
  return 0;
}
