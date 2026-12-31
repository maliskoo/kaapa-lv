// Paste into tiktok.com/tiktokstudio/upload after the film is uploaded and the caption is typed, then:  await when(9,'12','30')   (day of the month shown, hour, minute)
// It presses "Schedule" on the page only through go('Jan 9, 2027','12:30'), which looks at the values first.
window.W=ms=>new Promise(r=>setTimeout(r,ms));
window.fire=e=>{for(const t of ['pointerdown','mousedown','pointerup','mouseup','click'])e.dispatchEvent(new (t.startsWith('pointer')?PointerEvent:MouseEvent)(t,{bubbles:true,cancelable:true,view:window}))};
window.leaf=re=>[...document.querySelectorAll('div,span,button,p')].filter(e=>e.children.length===0&&re.test(e.textContent.trim())&&e.getBoundingClientRect().width>0)[0];
window.D=/^[A-Z][a-z]{2} \d{1,2}, 20\d\d$/;window.H=/^\d\d:\d\d$/;
window.when=async(d,h,m,next=0)=>{const l=[...document.querySelectorAll('label')].filter(e=>/^Schedule$/.test(e.textContent.trim()))[0];l&&l.click();await W(1500);fire(leaf(D));await W(900);for(let i=0;i<next;i++){fire(document.querySelector('button.DatePicker__nav[aria-label*="Next"]'));await W(700)}
 const b=[...document.querySelectorAll('button.DatePicker__day')].filter(e=>e.textContent.trim()===String(d)&&!e.disabled&&!/outside|other/i.test(e.className));fire(b[0]);await W(900);fire(leaf(H));await W(900);
 const pk=(q,v)=>[...q.querySelectorAll('button')].filter(e=>e.textContent.trim()===v)[0];for(const [i,v] of [[0,h],[1,m]]){const x=pk(document.querySelectorAll('.TimePicker__column')[i],v);x.scrollIntoView({block:'center'});fire(x);await W(600)}return leaf(D).textContent+' '+leaf(H).textContent};
window.go=(d,h)=>{if(leaf(D).textContent!==d||leaf(H).textContent!==h)return 'STOP '+leaf(D).textContent+' '+leaf(H).textContent;const b=[...document.querySelectorAll('button')].filter(e=>e.textContent.trim()==='Schedule'&&!e.disabled).pop();b.click();return 'pressed'};
