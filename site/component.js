// Import as a module from the directory containing the deployed index.html.
export class AnahitViewer extends HTMLElement {
  static observedAttributes = ['lang','start']
  connectedCallback() {
    if(!this.shadowRoot){
      this.attachShadow({mode:'open'}).innerHTML = `
        <style>:host{display:block;height:min(90vh,900px);min-height:320px;background:#101110}iframe{border:0;width:100%;height:100%;display:block}</style>
        <iframe allow="fullscreen" allowfullscreen loading="lazy"></iframe>`
    }
    this.update()
  }
  attributeChangedCallback(){ if(this.isConnected && this.shadowRoot)this.update() }
  update(){
    const url=new URL('./index.html',import.meta.url)
    const start=this.getAttribute('start')||'viewer',hy=this.lang==='hy'
    if(start!=='cover')url.searchParams.set(start==='process'?'process':'embed','1')
    if(hy)url.searchParams.set('lang','hy')
    const frame=this.shadowRoot.querySelector('iframe')
    frame.title=hy?'Անահիտ․ եռաչափ ցուցադրություն':'Anahit Project · interactive 3D exhibition'
    if(frame.src!==url.href) frame.src=url.href
  }
}
if(!customElements.get('anahit-viewer'))customElements.define('anahit-viewer',AnahitViewer)
