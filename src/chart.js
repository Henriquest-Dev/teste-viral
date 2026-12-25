// t em segundos, lane 0-3, h = polegar (L/R), d = duração (tecla de segurar)
// Mapa de demonstração a 120 bpm; será trocado pelo mapa da música.
const n=(t,lane,h,d=0)=>({t,lane,h,d});
export const chart=[
 n(1,1,'L'),n(1.5,2,'R'),n(2.5,0,'L'),n(3,1,'L'),n(3.25,2,'R'),
 n(4,0,'L'),n(4,3,'R'),n(4.5,1,'L'),n(4.75,2,'R'),n(5,0,'L'),n(5.25,3,'R'),n(5.5,1,'L'),
 n(6,1,'L'),n(6,3,'R'),n(6.5,0,'L'),n(6.75,2,'R'),n(7,1,'L'),n(7.25,3,'R'),n(7.5,0,'L'),n(7.5,2,'R'),
 n(8,1,'L',1),n(8.5,3,'R'),n(9.25,2,'R',.75),n(9.5,0,'L'),n(10.25,1,'L'),n(10.5,2,'R'),
 n(11,0,'L'),n(11,3,'R'),n(11.25,1,'L'),n(11.5,2,'R'),n(12,1,'L'),n(12,2,'R')];
