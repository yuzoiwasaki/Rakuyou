// Seeded checks of per-game opening selection and route isolation.
#ifdef NDEBUG
#error "Build this test with assertions enabled."
#endif
#include <cassert>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>
#include "bitboard.h"
#include "extended_board.h"
#include "shin_book.h"
#include "zobrist.h"

int main(int argc, char** argv) {
  if (argc != 3) return 2;
  Square::Init(); Bitboard::Init(); ExtendedBoard::Init(); Zobrist::Init();
  std::ifstream input(argv[2]);
  std::vector<Position> positions;
  std::vector<std::string> expected;
  for (std::string line; std::getline(input, line);) {
    std::istringstream tokens(line);
    std::string move, result;
    tokens >> result;
    Position position = Position::CreateStartPosition();
    while (tokens >> move) {
      Move parsed = Move::FromSfen(move, position);
      assert(position.MoveIsLegal(parsed));
      position.MakeMove(parsed);
    }
    positions.push_back(position); expected.push_back(result);
  }
  assert(positions.size() == 5);
  assert(positions[0] == positions[4]);
  ShinBook book(12345), untouched(12345);
  book.ReadFromFile(argv[1]); untouched.ReadFromFile(argv[1]);
  // A constructor also chooses a route for clients omitting usinewgame.
  assert(book.Probe(positions[0]) == untouched.Probe(positions[0]));
  int hineri_count = 0;
  for (int game = 0; game < 1000; ++game) {
    book.StartNewGame(); untouched.StartNewGame();
    // A lone route entry encountered first must not select that route.
    Move expected_choice = untouched.Probe(positions[0]);
    const bool hineri = expected_choice.ToSfen() == "2h2f";
    assert(book.Probe(positions[hineri ? 1 : 2]) == kMoveNone);
    assert(book.Probe(positions[hineri ? 2 : 1]).ToSfen() == expected[hineri ? 2 : 1]);
    // Shared positions must not change the route or consume another draw.
    assert(book.Probe(positions[3]).ToSfen() == expected[3]);
    Move choice = book.Probe(positions[0]);
    assert(choice == expected_choice);
    assert(choice.ToSfen() == "2h2f" || choice.ToSfen() == "7g7f");
    hineri_count += hineri;
    if (game == 0) book.ReadFromFile(argv[1]);  // isready must not reroll.
    for (int repeat = 0; repeat < 3; ++repeat) {
      assert(book.Probe(positions[0]) == choice);
      assert(book.Probe(positions[4]) == choice);
    }
    assert(book.Probe(positions[hineri ? 2 : 1]).ToSfen() == expected[hineri ? 2 : 1]);
    assert(book.Probe(positions[hineri ? 1 : 2]) == kMoveNone);
    assert(book.Probe(positions[3]).ToSfen() == expected[3]);
  }
  // Fixed seed keeps this distribution check reproducible.
  assert(hineri_count > 400 && hineri_count < 600);
  std::cout << "PASS 1000 games, hineri=" << hineri_count << '\n';
}
