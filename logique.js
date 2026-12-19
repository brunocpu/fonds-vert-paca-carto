// Logique pure de la carte (sans DOM ni Leaflet) : partagée par index.html et testée par tests/logique.test.js.

// Normalisation pour la recherche : sans accents, minuscules, apostrophes et tirets unifiés.
// Longueur conservée pour un texte NFC (utile au surlignage).
function norm(s){return (s||'').normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase().replace(/[’`´]/g,"'").replace(/[-‐–]/g,' ');}

function median(a){if(!a.length)return 0;const s=[...a].sort((x,y)=>x-y),m=s.length>>1;return s.length%2?s[m]:(s[m-1]+s[m])/2;}
function plural(n,sg,pl){return n>1?pl:sg;}
// Montants arrondis : « 1,2 M€ » à partir de 999 500 € (et non « 1000 k€ »), « 375 k€ », « 820 € » ;
// espace insécable avant l’unité, espace fine insécable avant « % »
function fmt(n){if(n>=999500)return(n/1e6).toFixed(1).replace('.',',')+' M€';if(n>=999.5)return Math.round(n/1e3)+' k€';return Math.round(n)+' €';}
function fmtPct(x,d){return (x*100).toFixed(d||0).replace('.',',')+' %';}

// Agrégat d'une liste de projets : nombre de dossiers distincts, montant, mesure la plus dotée
function summarize(fp){
  const byM={};let tot=0;const dossiers=new Set();
  fp.forEach(p=>{byM[p.demarche_short]=(byM[p.demarche_short]||0)+p.montant;tot+=p.montant;dossiers.add(p.dossier);});
  const top=Object.entries(byM).sort((a,b)=>b[1]-a[1])[0];
  return {count:dossiers.size,montant:tot,demarche_short:top?top[0]:''};
}

// Index de recherche : champs normalisés sur les communes (_n) et les projets (_nom, _por, _mes)
function indexData(ds){ds.forEach(d=>{d._n=norm(d.commune);d.projets.forEach(p=>{p._nom=norm(p.nom);p._por=norm(p.beneficiaire);p._mes=norm(p.demarche_short);});});}

// Un projet correspond-il à la requête normalisée q selon la portée ?
// Portée « all » : nom de la commune, intitulé, porteur ou mesure.
function projMatches(p,d,q,scope){
  if(!q)return true;
  const c=d._n.includes(q),n=p._nom.includes(q),b=p._por.includes(q),m=p._mes.includes(q);
  if(scope==='commune')return c;if(scope==='projet')return n;if(scope==='porteur')return b;if(scope==='mesure')return m;
  return c||n||b||m;
}

// Mesures présentes dans un jeu de données (millésime ou cumul) : seules celles-ci sont proposées dans le filtre
function mesuresPresentes(ds){const m=new Set();ds.forEach(d=>d.projets.forEach(p=>m.add(p.demarche_short)));return m;}

// Échelle des cercles FIXE : surface proportionnelle au montant (rayon ∝ √montant), la référence étant
// le plus grand cercle du cumul ; un rayon minimal garantit la visibilité des plus petits montants.
// rMax : rayon du plus grand cercle (réduit sur petit écran).
const R_MAX=28,R_MIN=1.5;
function makeRadius(refMax,rMax){rMax=rMax||R_MAX;return m=>Math.max(R_MIN,rMax*Math.sqrt(Math.max(m,0)/refMax));}

if(typeof module!=='undefined')module.exports={norm,median,plural,fmt,fmtPct,summarize,indexData,projMatches,mesuresPresentes,makeRadius,R_MAX,R_MIN};
