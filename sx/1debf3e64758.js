/*! © 2026 DipMapper.com, Torsten Sauter. All rights reserved. Reuse only as allowed at https://dipmapper.com/terms#rights */
(function(){
 'use strict';var D=document,b=D.querySelector('.dmMenuBtn'),m=D.getElementById('dmMenu');if(!b||!m)return;
 var previous=null,blocked=[];
 function focusables(){return Array.from(m.querySelectorAll('a[href],button,input,select,textarea,[tabindex]')).filter(function(e){return !e.disabled&&e.tabIndex>=0&&!e.hidden&&e.getClientRects().length});}
 function block(){blocked=[];var node=m;while(node&&node!==D.body){var parent=node.parentElement;if(!parent)break;Array.from(parent.children).forEach(function(e){if(e!==node&&!['SCRIPT','STYLE','LINK'].includes(e.tagName)){blocked.push([e,e.inert]);e.inert=true;}});node=parent;}}
 function set(on){if(on){previous=D.activeElement;m.hidden=false;b.setAttribute('aria-expanded','true');block();D.documentElement.style.overflow='hidden';(focusables()[0]||m).focus();}else{m.hidden=true;b.setAttribute('aria-expanded','false');blocked.forEach(function(x){x[0].inert=x[1];});blocked=[];D.documentElement.style.overflow='';(previous&&previous.isConnected?previous:b).focus();}}
 b.addEventListener('click',function(){set(m.hidden);});m.addEventListener('click',function(e){if(e.target===m||e.target.closest('.dmMenuX'))set(false);});
 D.addEventListener('keydown',function(e){if(m.hidden)return;if(e.key==='Escape'){e.preventDefault();set(false);return;}if(e.key!=='Tab')return;var a=focusables();if(!a.length){e.preventDefault();m.focus();return;}var i=a.indexOf(D.activeElement);if(e.shiftKey&&i<=0){e.preventDefault();a[a.length-1].focus();}else if(!e.shiftKey&&(i===a.length-1||i<0)){e.preventDefault();a[0].focus();}});
 D.addEventListener('focusin',function(e){if(!m.hidden&&!m.contains(e.target))(focusables()[0]||m).focus();});
 var p=location.pathname.replace(/\.html$/,'');m.querySelectorAll('a').forEach(function(a){if(a.getAttribute('href')===p){a.classList.add('on');a.setAttribute('aria-current','page');}});
})();