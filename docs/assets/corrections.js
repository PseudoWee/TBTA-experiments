// Suggested changes page: load each NIV verse from API.Bible when its row is opened.
// Nothing is saved in the browser or the repo, so the text shown is always current.
(function(){
var BASE="https://rest.api.bible/v1/bibles/78a9f6124f344018-01/verses/",
    QUERY="?content-type=text&include-notes=false&include-titles=false&include-chapter-numbers=false&include-verse-numbers=false&include-verse-spans=false&fums-version=3",
    key=window.APIBIBLE_KEY,cache={},
    rows=[].slice.call(document.querySelectorAll("details[data-verse]"));
function getVerse(id){
  if(!cache[id]){
    cache[id]=fetch(BASE+id+QUERY,{headers:{"api-key":key}}).then(function(r){
      if(!r.ok)throw new Error("HTTP "+r.status);
      return r.json();
    });
    cache[id].catch(function(){delete cache[id];}); // allow a retry on the next open
  }
  return cache[id];
}
function show(row){
  var text=row.querySelector(".niv"),credit=row.querySelector(".cr");
  if(!key){text.textContent="NIV text unavailable: API.Bible key not configured (see config.js).";return;}
  getVerse(row.dataset.verse).then(function(j){
    text.textContent=j.data.content.replace(/\s+/g," ").trim();
    credit.textContent=j.data.copyright+" Provided via ";
    var a=document.createElement("a");a.href="https://api.bible";a.textContent="API.Bible";
    credit.appendChild(a);credit.appendChild(document.createTextNode("."));
    document.getElementById("copyright").textContent=j.data.copyright;
    if(j.meta&&j.meta.fumsToken&&window.fums)window.fums("trackView",j.meta.fumsToken);
  }).catch(function(e){text.textContent="NIV text could not be loaded ("+e.message+"). Close and reopen this verse to try again.";});
}
rows.forEach(function(row){row.addEventListener("toggle",function(){if(row.open)show(row);});});

var find=document.getElementById("find"),found=document.getElementById("found");
find.addEventListener("input",function(){
  var q=find.value.trim().toLowerCase(),n=0;
  rows.forEach(function(r){var hit=r.dataset.ref.indexOf(q)>=0;r.hidden=!hit;if(hit)n++;});
  [].forEach.call(document.querySelectorAll(".main section"),function(s){s.hidden=!s.querySelector("details:not([hidden])");});
  found.textContent=q?n+(n===1?" verse":" verses"):"";
});
})();
