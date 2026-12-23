function ease(x){return x<0?0:x>1?1:1-Math.pow(1-x,3)}
function setT(t,D){
  var a=ease(t/0.9), o=Math.min(ease(t/0.35), ease((D-t)/0.35));
  document.body.style.opacity=o;
  var tx=document.querySelector('.txt,.c'); if(tx){tx.style.opacity=a; tx.style.transform='translateX('+(-40*(1-a))+'px)';}
  document.querySelectorAll('.win,.two').forEach(function(w,i){ if(w.classList.contains('win')&&w.parentElement.classList.contains('two'))return;
    var b=ease((t-0.15)/1.1), z=1+0.035*(t/D);
    w.style.transform='translateY('+(50*(1-b))+'px) scale('+z+')'; w.style.opacity=b; w.style.transformOrigin='60% 40%';});
  var img=document.querySelector('.win img'); if(img&&!document.querySelector('.two')){ img.style.objectPosition='0 '+(-0*(t/D))+'px'; }
}
