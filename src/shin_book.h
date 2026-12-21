#ifndef SHIN_BOOK_H_
#define SHIN_BOOK_H_

#include <string>
#include <random>
#include <vector>
#include "move.h"
#include "position.h"

// A position-based book. Optional Black routes are selected at game start;
// untagged entries remain shared by both routes.
class ShinBook {
 public:
  ShinBook() : ShinBook(std::random_device{}()) {}
  explicit ShinBook(unsigned seed) : random_(seed) { DrawRoute(); }
  void ReadFromFile(const std::string& file_name);
  void StartNewGame();
  Move Probe(const Position& position);

 private:
  enum class Route { kShared, kRightKing, kHineri };
  void DrawRoute();
  struct Entry {
    Position position;
    Move move;
    Route route;
  };
  std::vector<Entry> entries_;
  Route selected_route_;
  std::mt19937 random_;
};

#endif  // SHIN_BOOK_H_
