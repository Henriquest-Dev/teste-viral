// b em batidas, lane 0-3, h = polegar (L/R), d = duração em batidas (tecla de segurar)
// Mapa de demonstração; será trocado pelo mapa da música.
const n=(b,lane,h,d=0)=>({b,lane,h,d});
export const DROP=9, PEAK=20, CARD=99, TUT_END=9; // fim do tutorial, em batidas
export const END=32;
export const notes=[
 n(3,1,'L'),n(4,2,'R'),n(5,1,'L'),n(6,2,'R'),n(8,0,'L'),n(8,3,'R'),
 n(11,1,'L'),n(12,2,'R'),n(13,0,'L'),n(13.5,3,'R'),n(14,1,'L'),n(15,0,'L'),n(15,2,'R'),
 n(16,1,'L'),n(16.5,2,'R'),n(17,0,'L'),n(17.5,3,'R'),n(18,1,'L'),n(18,3,'R'),n(19,0,'L'),
 n(20,1,'L',2),n(21,3,'R'),n(22.5,2,'R',1.5),n(23,0,'L'),
 n(24.5,1,'L'),n(25,2,'R'),n(25.5,0,'L'),n(26,3,'R'),n(26.5,1,'L'),n(27,0,'L'),n(27,3,'R'),
 n(28,1,'L'),n(28.5,2,'R'),n(29,0,'L'),n(29.5,3,'R'),n(30,1,'L'),n(30,2,'R')];
// mensagens no círculo: inglês grande, português por baixo
export const messages=[
 {b:11.1,en:'Nice!',pt:'Boa!'},{b:15.1,en:'Perfect!',pt:'Perfeito!'},{b:18.1,en:'Nailed it!',pt:'Acertaste em cheio!'},
 {b:22.1,en:'Keep going!',pt:'Continua!'},{b:25.1,en:"Don't stop!",pt:'Não pares!'},{b:27.1,en:'On fire!',pt:'Estás imparável!'},{b:30.1,en:'Amazing!',pt:'Incrível!',len:3}];
