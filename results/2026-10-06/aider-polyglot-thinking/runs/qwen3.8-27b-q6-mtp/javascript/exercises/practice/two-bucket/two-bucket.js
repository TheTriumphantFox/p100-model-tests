export class TwoBucket {
  constructor(bucketOne, bucketTwo, goal, startBucket) {
    this.bucketOne = bucketOne;
    this.bucketTwo = bucketTwo;
    this.goal = goal;
    this.startBucket = startBucket;
  }

  solve() {
    const sizeOne = this.bucketOne;
    const sizeTwo = this.bucketTwo;
    const goal = this.goal;
    const startBucket = this.startBucket;

    if (goal > sizeOne && goal > sizeTwo) {
      throw new Error('No solution possible');
    }

    const isForbidden = (a, b) => {
      if (startBucket === 'one') return a === 0 && b === sizeTwo;
      return b === 0 && a === sizeOne;
    };

    const visited = new Set();
    const queue = [];

    const initialState = [0, 0];
    queue.push({ state: initialState, moves: 0 });
    visited.add('0,0');

    while (queue.length > 0) {
      const { state, moves } = queue.shift();
      const [a, b] = state;

      if (a === goal || b === goal) {
        if (a === goal) {
          return { moves, goalBucket: 'one', otherBucket: b };
        }
        return { moves, goalBucket: 'two', otherBucket: a };
      }

      const nextStates = [];

      // Fill bucket one
      nextStates.push([sizeOne, b]);
      // Fill bucket two
      nextStates.push([a, sizeTwo]);
      // Empty bucket one
      nextStates.push([0, b]);
      // Empty bucket two
      nextStates.push([a, 0]);
      // Pour bucket one into bucket two
      const pourOneToTwo = Math.min(a, sizeTwo - b);
      nextStates.push([a - pourOneToTwo, b + pourOneToTwo]);
      // Pour bucket two into bucket one
      const pourTwoToOne = Math.min(b, sizeOne - a);
      nextStates.push([a + pourTwoToOne, b - pourTwoToOne]);

      for (const [na, nb] of nextStates) {
        if (isForbidden(na, nb)) continue;
        const key = `${na},${nb}`;
        if (visited.has(key)) continue;
        visited.add(key);
        queue.push({ state: [na, nb], moves: moves + 1 });
      }
    }

    throw new Error('No solution possible');
  }
}
