// Lettres et figures de l'identité FENOURIA (même source que le site).
/**
 * Les huit modules de FENOURIA et les figures qu'ils composent.
 * Les mêmes données servent à la scène 3D (scripts/scene.ts) et au dessin SVG
 * de secours (components/Figure.astro) : une figure se modifie ici, une seule fois.
 */
const INK = '#1C1026', CORAL = '#FF6F52', BLUE = '#BFDBFF', WHITE = '#FFFFFF';

/** Tracés du logo, dans une case de 100 × 100. */
const LETTERS = {
  F: 'M0 0H100A42 42 0 0 1 58 42H40V50H86A30 30 0 0 1 56 80H40V100H0Z',
  E: 'M0 0H86A14 14 0 0 1 86 28H44V36H86A14 14 0 0 1 86 64H44V72H86A14 14 0 0 1 86 100H0Z',
  N: 'M0 0H50A50 50 0 0 1 100 50V100H62V58A12 12 0 0 0 38 58V100H0Z',
  O: 'M50 0A50 50 0 0 1 50 100A50 50 0 0 1 50 0ZM50 34A16 16 0 0 0 50 66A16 16 0 0 0 50 34Z',
  U: 'M0 0H38V42A12 12 0 0 0 62 42V0H100V50A50 50 0 0 1 0 50Z',
  R: 'M0 0H70A29 29 0 0 1 70 58A42 42 0 0 1 100 100H56A18 18 0 0 0 40 82V100H0ZM58 19A10 10 0 0 0 58 39A10 10 0 0 0 58 19Z',
  I: 'M50 0A22 22 0 0 1 50 44A22 22 0 0 1 50 0ZM28 52H72V100H28Z',
  A: 'M0 100V50A50 50 0 0 1 100 50V100H64V82H36V100ZM50 32A15 15 0 0 0 50 62A15 15 0 0 0 50 32Z',
} ;

const WORD = ['F', 'E', 'N', 'O', 'U', 'R', 'I', 'A'];

/** x, y : centre (y vers le bas) ; z : avancée ; s : taille ; q : quarts de tour ; c : couleur. */

/** Plaque : support plat derrière les modules. x, y : centre ; r : rayon des angles. */

const m=(x,y,s,c,q=0,z=0)=> ({ x, y, z, s, q, c });

const FIGURES = {
  /** Le nom, sur deux lignes. */
  mot: {
    w: 4.54, h: 2.18, tilt: [0.1, -0.26],
    mods: {
      F: m(0.5, 0.5, 1, CORAL), E: m(1.68, 0.5, 1, INK), N: m(2.86, 0.5, 1, INK), O: m(4.04, 0.5, 1, INK),
      U: m(0.5, 1.68, 1, INK), R: m(1.68, 1.68, 1, INK), I: m(2.86, 1.68, 1, INK), A: m(4.04, 1.68, 1, INK),
    },
  },
  /** Planche de marque : un grand signe et ses déclinaisons. */
  marque: {
    w: 5.24, h: 3.12, tilt: [0.16, 0.34],
    mods: {
      F: m(1.03, 1.03, 2.06, CORAL, 0, 0.12), O: m(4.21, 2.09, 2.06, BLUE, 0, 0.12),
      E: m(2.62, 0.5, 0.92, WHITE, 2), N: m(3.68, 0.5, 0.92, WHITE, 1), U: m(4.74, 0.5, 0.92, WHITE),
      R: m(2.62, 1.56, 0.92, BLUE), A: m(2.62, 2.62, 0.92, WHITE, 2), I: m(0.5, 2.62, 0.92, WHITE, 1),
    },
  },
  /** Fenêtre de navigateur. */
  web: {
    w: 5.4, h: 3.8, tilt: [0.2, -0.42],
    plates: [
      { x: 2.7, y: 1.9, z: -0.3, w: 5.4, h: 3.8, r: 0.22, c: BLUE },
      { x: 2.7, y: 0.36, z: -0.12, w: 5, h: 0.44, r: 0.1, c: WHITE },
    ],
    mods: {
      O: m(0.5, 0.36, 0.26, INK, 0, 0.06), I: m(0.86, 0.36, 0.28, INK, 0, 0.06), A: m(1.22, 0.36, 0.26, INK, 0, 0.06),
      F: m(1.4, 2.2, 2.4, CORAL, 0, 0.35), E: m(3.42, 1.55, 1.1, INK, 0, 0.12), N: m(4.62, 1.55, 1.1, INK, 0, 0.12),
      U: m(3.42, 2.85, 1.1, INK, 0, 0.12), R: m(4.62, 2.85, 1.1, INK, 0, 0.12),
    },
  },
  /** Réseau : un centre, sept tâches reliées. */
  ia: {
    w: 5, h: 4.4, tilt: [0.5, 0.3], orbit: true,
    links: [['O', 'F'], ['O', 'E'], ['O', 'N'], ['O', 'U'], ['O', 'R'], ['O', 'I'], ['O', 'A']],
    mods: {
      O: m(2.5, 2.2, 1.5, WHITE, 0, 0.25),
      F: m(2.5, 0.4, 0.8, CORAL, 0, 0.1), E: m(4.05, 0.98, 0.7, BLUE), N: m(4.6, 2.55, 0.8, WHITE, 0, 0.1),
      U: m(3.42, 3.95, 0.7, BLUE), R: m(1.58, 3.95, 0.8, WHITE, 0, 0.1), I: m(0.4, 2.55, 0.9, BLUE), A: m(0.95, 0.98, 0.7, WHITE),
    },
  },
  /** Appareil photo et sa planche-contact. */
  image: {
    w: 5.2, h: 4.5, tilt: [0.14, 0.42],
    plates: [
      { x: 2.6, y: 1.75, z: -0.35, w: 4.6, h: 2.6, r: 0.3, c: BLUE },
      { x: 2.6, y: 0.33, z: -0.35, w: 1.5, h: 0.5, r: 0.1, c: BLUE },
      { x: 2.6, y: 3.95, z: -0.1, w: 5.2, h: 1.02, r: 0.08, c: WHITE },
    ],
    mods: {
      O: m(2.6, 1.8, 2.1, INK, 0, 0.5), F: m(0.86, 1.02, 0.7, CORAL, 0, 0.05), I: m(4.3, 0.98, 0.6, INK, 1, 0.05),
      E: m(0.62, 3.95, 0.72, INK, 0, 0.1), N: m(1.61, 3.95, 0.72, INK, 0, 0.1), U: m(2.6, 3.95, 0.72, INK, 0, 0.1),
      R: m(3.59, 3.95, 0.72, INK, 0, 0.1), A: m(4.58, 3.95, 0.72, INK, 0, 0.1),
    },
  },
  /** Conversation : deux bulles qui se répondent. */
  com: {
    w: 5.2, h: 3.9, tilt: [0.12, -0.34],
    plates: [
      { x: 2.1, y: 0.9, z: -0.2, w: 4.2, h: 1.6, r: 0.5, c: BLUE },
      { x: 0.55, y: 1.62, z: -0.2, w: 0.5, h: 0.5, r: 0.05, c: BLUE },
      { x: 3.1, y: 2.85, z: 0.15, w: 4.2, h: 1.6, r: 0.5, c: WHITE },
      { x: 4.65, y: 3.57, z: 0.15, w: 0.5, h: 0.5, r: 0.05, c: WHITE },
    ],
    mods: {
      F: m(0.75, 0.9, 0.86, CORAL, 0, 0.1), E: m(1.68, 0.9, 0.78, INK, 0, 0.1), N: m(2.56, 0.9, 0.78, INK, 0, 0.1), O: m(3.44, 0.9, 0.78, INK, 0, 0.1),
      U: m(1.78, 2.85, 0.78, INK, 0, 0.45), R: m(2.66, 2.85, 0.78, INK, 0, 0.45), I: m(3.45, 2.85, 0.78, INK, 0, 0.45), A: m(4.24, 2.85, 0.78, INK, 0, 0.45),
    },
  },
};
