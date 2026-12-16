export const transpose = (text) => {
  if (text.length === 0) return [];

  const maxLen = Math.max(...text.map((row) => row.length));
  const result = [];

  for (let col = 0; col < maxLen; col++) {
    // Find the last row that actually has a character at this column
    let lastRow = -1;
    for (let rowIdx = text.length - 1; rowIdx >= 0; rowIdx--) {
      if (text[rowIdx].length > col) {
        lastRow = rowIdx;
        break;
      }
    }

    if (lastRow === -1) continue;

    let row = '';
    for (let rowIdx = 0; rowIdx <= lastRow; rowIdx++) {
      if (col < text[rowIdx].length) {
        row += text[rowIdx][col];
      } else {
        row += ' ';
      }
    }
    result.push(row);
  }

  return result;
};
