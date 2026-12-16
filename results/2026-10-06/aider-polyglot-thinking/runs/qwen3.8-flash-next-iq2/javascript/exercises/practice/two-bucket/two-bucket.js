export class TwoBucket {
  constructor(sizeOne, sizeTwo, goal, startBucket) {
    this.sizeOne = sizeOne;
    this.sizeTwo = sizeTwo;
    this.goal = goal;
    this.startBucket = startBucket;
  }

  solve() {
    let startState;
    if (this.startBucket === 'one') {
      startState = [this.sizeOne, 0];
    } else {
      startState = [0, this.sizeTwo];
    }

    let queue = [[startState[0], startState[1], 1]];
    let visited = new Set();
    visited.add(`${startState[0]},${startState[1]}`);

    while (queue.length > 0) {
      let [b1, b2, moves] = queue.shift();

      if (b1 === this.goal) {
        return { moves, goalBucket: 'one', otherBucket: b2 };
      }
      if (b2 === this.goal) {
        return { moves, goalBucket: 'two', otherBucket: b1 };
      }

      let nextStates = [];
      // Fill bucket 1
      nextStates.push([this.sizeOne, b2]);
      // Fill bucket 2
      nextStates.push([b1, this.sizeTwo]);
      // Empty bucket 1
      nextStates.push([0, b2]);
      // Empty bucket 2
      nextStates.push([b1, 0]);
      // Pour bucket 1 into bucket 2
      let pour1to2 = Math.min(b1, this.sizeTwo - b2);
      nextStates.push([b1 - pour1to2, b2 + pour1to2]);
      // Pour bucket 2 into bucket 1
      let pour2to1 = Math.min(b2, this.sizeOne - b1);
      nextStates.push([b1 + pour2to1, b2 - pour2to1]);

      for (let [nb1, nb2] of nextStates) {
        let key = `${nb1},${nb2}`;
        if (visited.has(key)) continue;

        if (this.startBucket === 'one') {
          if (nb1 === 0 && nb2 === this.sizeTwo) continue;
        } else {
          if (nb2 === 0 && nb1 === this.sizeOne) continue;
        }

        visited.add(key);
        queue.push([nb1, nb2, moves + 1]);
      }
    }

    throw new Error('No solution found');
  }
}
