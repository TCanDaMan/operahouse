// Opening tune, bars 1 to 6, from the published analysis used by the first sample. [beat, length, midi]
export const TUNE=[[1,1.5,56],[2.5,1.5,60],[4,.75,63],[4.75,.25,65],[5,1.5,65],[6.5,1,67],[7.5,.5,68],[8,1,67],[9,.75,60],[9.75,.25,62],[10,2.5,63],[12.5,.5,56],[13,.5,58],[13.5,.5,60],[14,2.5,61],[16.5,1,60],[17.5,2,58],[19.5,.5,60],[20,2,60]];
export const tuneScore=TUNE.map(([t,d,m])=>({t,d,m:[m]}));
