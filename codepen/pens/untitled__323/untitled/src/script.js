document.addEventListener("DOMContentLoaded",()=>{

  // Load external JSON data for P.O.P. and reflections

  fetch("data/pop_manifest.json")

    .then(r=>r.json())

    .then(data=>{

      const container=document.getElementById("popContainer");

      container.innerHTML = "<pre>"+JSON.stringify(data,null,2)+"</pre>";

    });

  fetch("data/reflections.json")

    .then(r=>r.json())

    .then(refs=>{

      const list=document.getElementById("reflectionsList");

      list.innerHTML = refs.map(r=>`<h3>${r.title}</h3><p>${r.text}</p>`).join("");

    });

});
[

  {"title":"Harmony Lock","text":"Held to the heart’s plate at creator frequency; full-body resonance."},

  {"title":"Whispering Wind","text":"Dusk field with a loyal dog; translucent wind reminding the walk of Rooms."},

  {"title":"Mushmup Node","text":"Vulnerability → Humor → Connection → Trust → Funding."}

]