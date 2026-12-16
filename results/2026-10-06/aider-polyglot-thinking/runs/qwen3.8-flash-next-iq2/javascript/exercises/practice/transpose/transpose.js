//
// This is only a SKELETON file for the 'Transpose' exercise. It's been provided as a
// convenience to get you started writing code faster.
//

export const transpose = (input) => {
  if (input.length === 0) {
    return [];
  }

  const maxRowLength = Math.max(...input.map((row) => row.length));
  const transposed = [];

  for (let i = 0; i < maxRowLength; i++) {
    let transposedRow = '';
    for (let j = 0; j < input.length; j++) {
      const char = input[j][i];
      if (char !== undefined) {
        transposedRow += char;
      } else {
        transposedRow += ' ';
      }
    }
    transposed.push(transposedRow);
  }

  return transposed;
};
