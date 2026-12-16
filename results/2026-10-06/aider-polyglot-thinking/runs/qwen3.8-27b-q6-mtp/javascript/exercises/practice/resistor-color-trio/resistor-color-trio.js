//
// This is only a SKELETON file for the 'Resistor Color Trio' exercise. It's been provided as a
// convenience to get you started writing code faster.
//

export class ResistorColorTrio {
  constructor(colors) {
    this.colors = colors;
  }

  get label() {
    const values = {
      black: 0,
      brown: 1,
      red: 2,
      orange: 3,
      yellow: 4,
      green: 5,
      blue: 6,
      violet: 7,
      grey: 8,
      white: 9,
    };

    const [first, second, third] = this.colors;

    for (const color of this.colors) {
      if (!(color in values)) {
        throw new Error(`invalid color: ${color}`);
      }
    }

    const mainValue = values[first] * 10 + values[second];
    const totalOhms = mainValue * Math.pow(10, values[third]);

    let value;
    let unit;

    if (totalOhms >= 1000000000) {
      value = totalOhms / 1000000000;
      unit = 'gigaohms';
    } else if (totalOhms >= 1000000) {
      value = totalOhms / 1000000;
      unit = 'megaohms';
    } else if (totalOhms >= 1000) {
      value = totalOhms / 1000;
      unit = 'kiloohms';
    } else {
      value = totalOhms;
      unit = 'ohms';
    }

    return `Resistor value: ${value} ${unit}`;
  }
}
