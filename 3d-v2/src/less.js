// How much of the grass and fur is drawn at each level of quality (0 best). Fewer blades are drawn wider, so coats and meadows stay as thick.
import {uniform} from 'three/tsl';
export const LESS=[.62,.42,.27],WIDE=[1.24,1.5,1.85],fat=uniform(WIDE[0]);
