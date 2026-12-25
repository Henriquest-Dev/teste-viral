// A música define o tema: cores, velocidade, força do brilho e do pulso.
const dark={dream:false,body:'#0a0e1a',track:'#070a14',env:'#04060d',bloom:.34,thr:.62,expo:1.05,speed:8.2,kick:.05,bpm:120};
export const themes={
 neon:{...dark,L:'#ff6a2b',R:'#18c8ff'},                                  // pop / eletrónica
 phonk:{...dark,L:'#ff1f3d',R:'#c9d6ff',bloom:.42,speed:9,kick:.12},      // phonk / trap
 tropical:{...dark,L:'#ffb01f',R:'#19e08a',body:'#0d130c',kick:.07},      // funk / afro
 smooth:{dream:true,L:'#ff4f7b',R:'#2f7dff',body:'#1b0f33',track:'#e9dcff',env:'#b9a4e8',bloom:.22,thr:.93,expo:1,speed:7,kick:.02,bpm:92}, // calma / fofa
};
themes.dream=themes.smooth;
