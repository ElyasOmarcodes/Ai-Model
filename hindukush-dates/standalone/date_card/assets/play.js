'use strict';
/* Joins the film to whoever renders it: HyperFrames asks for one moment after the other (hf-seek), make_video() for film.frame() */
{
  const canvas = document.getElementById('film'), side = +(new URLSearchParams(location.search).get('size') || Math.round(1080*(window.devicePixelRatio || 1)));
  canvas.width = canvas.height = side;
  let film = null, wanted = 0;
  const text = bytes => new Promise(done => { const r = new FileReader(); r.onload = () => done(r.result.slice(r.result.indexOf(',')+1)); r.readAsDataURL(new Blob([bytes])); });
  window.filmReady = makeFilm(canvas, window.FILM).then(f => { film = window.film = f; f.frame = t => text(f.yuv(t)); f.draw(wanted); });
  window.__hf = window.__hf || {};
  (window.__hf.buildReady = window.__hf.buildReady || {}).film = window.filmReady;
  window.addEventListener('hf-seek', e => {
    wanted = e.detail.time;
    if (film) film.draw(wanted); else if (e.detail.waitUntil) e.detail.waitUntil(window.filmReady.then(() => film.draw(wanted))); });
}
