const $ = id => document.querySelector(id)
const fmt = (x, n=0) => x.toLocaleString('es-CL',{maximumFractionDigits:n,minimumFractionDigits:n})
const pesos = x => '$'+fmt(x)
const tasa = x => fmt(100*x,1)+' %'
const dimensiones = ['Prospección','Búsqueda','Remarketing']
const campos = ['gasto','impresiones','clics','eventos','whatsapp','conversaciones','clientes','ingresos']
const etiquetas = {clics:'Clics en anuncios',whatsapp:'Sesiones con clic en WhatsApp',conversaciones:'Conversaciones',clientes:'Clientes nuevos'}
let objetivo = 'clientes'
let seleccion = []

function sumar(filas){
  const total = {}
  for(const clave of campos) total[clave]=filas.reduce((s,d)=>s+d[clave],0)
  total.cpa=total.gasto/total.clientes
  total.roas=total.ingresos/total.gasto
  return total
}
function barra(texto,valor,fraccion,extra=''){
  return `<div class="fila">${texto}<b>${valor}</b>${extra}</div><div class="pista"><div style="width:${100*fraccion}%"></div></div>`
}
function escenario(){
  const [p,b,r]=seleccion
  const porcentaje=Number($('#mover').value)
  const monto=p.gasto*porcentaje/100
  const base=p.clientes+b.clientes+r.clientes
  const resultado=base+monto*(1/b.cpa-1/p.cpa)
  $('#porcentaje').textContent=porcentaje+' %'
  $('#escenario').innerHTML=`<b>${pesos(monto)} reasignados</b>De ${base} a ${fmt(resultado,1)} clientes estimados.<br>Búsqueda recibiría ${pesos(b.gasto+monto)} y prospección quedaría en ${pesos(p.gasto-monto)}.`
}
function costos(){
  const lista=seleccion.map(x=>[x.campana,x.gasto/x[objetivo]]).sort((a,b)=>a[1]-b[1])
  $('#costos').innerHTML=lista.map(([c,v])=>barra(c,pesos(v),v/lista[2][1])).join('')
  const ganadores=lista.filter(x=>x[1]===lista[0][1]).map(x=>x[0]).join(' y ')
  $('#lectura').textContent='Menor costo por '+({whatsapp:'sesión con clic',conversaciones:'conversación',clientes:'cliente'}[objetivo])+': '+ganadores+' ('+pesos(lista[0][1])+'). '+(objetivo==='clientes'?'Compara también el volumen de ventas.':'Cambia a Cliente para contrastar con las ventas.')
  for(const boton of document.querySelectorAll('.tabs button')) boton.setAttribute('aria-pressed',boton.id===objetivo)
}
function render(){
  const filas=datos.filter(d=>(!$('#mes').value || d.mes===$('#mes').value) && (!$('#pagina').value || d.pagina===$('#pagina').value))
  const t=sumar(filas)
  seleccion=dimensiones.map(campana=>({campana,...sumar(filas.filter(d=>d.campana===campana))}))
  $('#kpi').innerHTML=[['Inversión',pesos(t.gasto)],['Clientes nuevos',t.clientes],['Costo por cliente',pesos(t.cpa)],['ROAS',fmt(t.roas,2)+'×']].map(([k,v])=>`<div><span>${k}</span><b>${v}</b></div>`).join('')
  $('#alcance').textContent=fmt(t.impresiones)+' impresiones · '+tasa(t.clics/t.impresiones)+' de CTR'
  $('#embudo').innerHTML=Object.keys(etiquetas).map(k=>barra(etiquetas[k],fmt(t[k]),t[k]/t.clics,'<span>'+tasa(t[k]/t.clics)+'</span>')).join('')
  $('#nota').textContent='Porcentajes sobre clics en anuncios. Se agruparon '+fmt(t.eventos)+' clics en WhatsApp en '+t.whatsapp+' sesiones distintas.'
  $('tbody').innerHTML=seleccion.map(d=>'<tr>'+[d.campana,pesos(d.gasto),tasa(d.clics/d.impresiones),pesos(d.gasto/d.clics),d.whatsapp,d.conversaciones,d.clientes,pesos(d.cpa),pesos(d.ingresos),fmt(d.roas,2)+'×'].map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')
  costos()
  escenario()
}
$('#descarga').onclick=()=>{
  const columnas=Object.keys(seleccion[0])
  const csv=['mes,pagina,'+columnas.join(','),...seleccion.map(d=>[$('#mes').value||'Trimestre',$('#pagina').value||'Ambas',...columnas.map(c=>d[c])].join(','))].join('\n')
  const a=document.createElement('a')
  a.href=URL.createObjectURL(new Blob(['\uFEFF'+csv],{type:'text/csv;charset=utf-8'}))
  a.download='campanas-seleccion.csv'
  a.click()
  setTimeout(()=>URL.revokeObjectURL(a.href),1000)
}
$('#mover').oninput=escenario
for(const control of document.querySelectorAll('select')) control.onchange=render
for(const boton of document.querySelectorAll('.tabs button')) boton.onclick=()=>{objetivo=boton.id;costos()}
render()
