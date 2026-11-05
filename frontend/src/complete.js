/** Shared navigation and directory discovery; native HTML remains the baseline. */
if(matchMedia('(max-width:600px)').matches)document.querySelectorAll('.ce-toc>details').forEach(details=>details.open=false);
document.querySelectorAll('[data-appointment-form][hidden]').forEach(form=>{if(form.dataset.appointmentController==='v2')form.hidden=false});
document.querySelectorAll('[data-patient-type]').forEach(select=>select.addEventListener('change',()=>{const field=select.form.querySelector('[data-opd-field]');if(field)field.hidden=select.value!=='Existing patient'}));
document.querySelectorAll('.ce-navigation').forEach(menu=>{
 menu.addEventListener('focusout',event=>{if(menu.open&&event.relatedTarget&&!menu.contains(event.relatedTarget))menu.open=false});
 menu.addEventListener('keydown',event=>{if(event.key==='Escape'){menu.open=false;menu.querySelector('summary').focus()}});
 menu.querySelectorAll('a').forEach(link=>link.addEventListener('click',()=>menu.open=false));
 document.addEventListener('pointerdown',event=>{if(menu.open&&!menu.contains(event.target))menu.open=false});
});
document.querySelectorAll('[data-directory]').forEach(directory=>{
 const input=directory.querySelector('input[type=search]'),items=[...directory.querySelectorAll('[data-entry]')],count=directory.querySelector('[data-result-count]');
 if(!input)return;
 input.hidden=false;directory.querySelector('[data-directory-search]')?.removeAttribute('hidden');
 input.addEventListener('input',()=>{const query=input.value.trim().toLocaleLowerCase();let visible=0;items.forEach(item=>{item.hidden=!item.textContent.toLocaleLowerCase().includes(query);if(!item.hidden)visible++});count.textContent=visible+' published pages';directory.querySelector('[data-no-results]').hidden=visible!==0;});
});
