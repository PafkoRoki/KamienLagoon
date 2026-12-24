// Kształt krawędzi szkła, wspólny dla galerii i ekranu startowego.
// Główne wybrzuszenie leży w złotym podziale wysokości, a proporcje i częstotliwości mają się do siebie jak 1 : 1,618,
// więc fala nie jest symetryczna i nigdzie się nie powtarza.

export const GOLDEN = 0.618034;
const GOLDEN_ANGLE = 2.399963;

export const liquidShape = `
float bell(float x) { return exp(-x * x); }

// główne wybrzuszenie: z jednej strony strome, z drugiej łagodne, zawsze dłuższe w stronę dalszej krawędzi
float bulge(float y, float centre) {
  float side = centre > 0.5 ? 1.0 : -1.0;
  float d = (y - centre) * side;
  return bell(d * (d > 0.0 ? 6.0 : 3.7));
}

// mniejsza fala w przeciwną stronę, za główną
float echo(float y, float centre) {
  float side = centre > 0.5 ? 1.0 : -1.0;
  return bell((y - centre + side * 0.472) * 6.8);
}

float ripple(float y, float seed) {
  return 0.016 * sin(y * 3.88 + seed) + 0.011 * sin(y * 10.17 + seed * 1.618) + 0.005 * sin(y * 16.45 - seed * 2.618);
}
`;

/** Miejsce i faza kolejnej fali: na zmianę 0,618 i 0,382 wysokości, z małym przesunięciem, żeby żadna nie była taka sama. */
export function nextWave(n: number) {
  const base = n % 2 ? 1 - GOLDEN : GOLDEN;
  const shift = (((n * GOLDEN) % 1) - 0.5) * 0.09;
  return { centre: base + shift, seed: 0.8 + n * GOLDEN_ANGLE };
}
