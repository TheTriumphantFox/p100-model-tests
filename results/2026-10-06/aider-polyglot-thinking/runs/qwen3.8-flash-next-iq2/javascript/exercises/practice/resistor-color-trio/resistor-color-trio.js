//
// This is only a SKELETON file for the 'Resistor Color Trio' exercise. It's been provided as a
// convenience to get you started writing code faster.
//

export class ResistorColorTrio {
  constructor(colors) {
    this.colors = colors;
  }

  get label() {
    const COLORS = ['black', 'brown', 'red', 'orange', 'yellow', 'green', 'blue', 'violet', 'grey', 'white'];

    for (const color of this.colors) {
      if (COLORS.indexOf(color) === -1) {
        throw new Error('invalid color');
      }
    }

    const first = COLORS.indexOf(this.colors[0]);
    const second = COLORS.indexOf(this.colors[1]);
    const multiplier = COLORS.indexOf(this.colors[2]);

    const value = (first * 10 + second) * Math.pow(10, multiplier);

    if (value >= 1000000000) {
      return `Resistor value: ${value / 1000000000} gigaohms`;
    } else if (value >= 1000000) {
      return `Resistor value: ${value / 1000000} megaohms`;
    } else if (value >= 1000) {
      return `Resistor value: ${value / 1000} kiloohms`;
    } else {
      return `Resistor value: ${value} ohms`;
    }
  }
}
