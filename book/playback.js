// Each chapter draws one frame and returns its optional animation function.
// A trace can end with either a static result or an animated final step.
function playDiagram(times, draw) {
  const stages = $$('#stages i');
  const end = stages.length - 1;
  const narrow = matchMedia('(max-width:760px)');
  const options = $$('.options button');
  let step = 0, alternate = false, playing = false, elapsed = 0;
  let frame, last, animate, drawnStep = -1;

  function move() {
    const still = reduce || (!playing && !elapsed);
    const fraction = still || !times[step] ? 1 : elapsed / times[step];
    stages[step].style.setProperty('--part', fraction);
    animate?.(fraction, still);
  }

  function render() {
    animate = draw(step, alternate, narrow.matches, drawnStep !== step);
    drawnStep = step;
    $('#stepNo').textContent = (step + 1) + ' / ' + stages.length;
    stages.forEach((bar, i) => bar.className = i === step ? 'now' : i < step ? 'past' : '');
    const focus = document.activeElement;
    $('#dagPrev').disabled = step === 0;
    $('#dagNext').disabled = step === end;
    if (focus?.disabled && focus.closest('.dagControls')) $('#dagPlay').focus({preventScroll:true});
    const replay = step === end && !playing && !elapsed;
    $('#dagPlay span').textContent = translate(playing ? 'Pause' : replay ? 'Replay' : step || elapsed ? 'Resume' : 'Play');
    $('#dagPlay use').setAttribute('href', playing ? '#pause' : replay ? '#restart' : '#play');
    move();
  }

  function tick(time) {
    elapsed += Math.max(0, time - last);
    last = time;
    if (elapsed >= times[step]) {
      elapsed = 0;
      if (step === end) playing = false;
      else {
        step++;
        playing = Boolean(times[step]);
      }
      render();
    } else move();
    if (playing) frame = requestAnimationFrame(tick);
  }

  function seek(index, play = false, offset = 0) {
    cancelAnimationFrame(frame);
    step = index;
    elapsed = offset;
    playing = play;
    render();
    last = performance.now();
    if (playing) frame = requestAnimationFrame(tick);
  }

  on('#dagPlay', () => seek(step === end && !playing && !elapsed ? 0 : step, !playing, elapsed));
  on('#dagPrev', () => seek(step - 1));
  on('#dagNext', () => seek(step + 1));
  $('.dagControls').addEventListener('keydown', e => {
    if (e.metaKey || e.ctrlKey || e.altKey || e.shiftKey) return;
    const target = {ArrowLeft: step - 1, ArrowRight: step + 1, Home: 0, End: end}[e.key];
    if (target === undefined) return;
    e.preventDefault();
    if (target >= 0 && target <= end) seek(target);
  });

  // Compare outcomes immediately. Replay then follows the selected path.
  options.forEach((button, index) => button.onclick = () => {
    alternate = index === 1;
    options.forEach((option, i) => option.setAttribute('aria-pressed', String(index === i)));
    $$('#principle p').forEach((p, i) => p.hidden = index !== i);
    seek(end);
    const top = $('#pattern').getBoundingClientRect().top;
    const header = $('header').offsetHeight;
    const bottom = $('#principle').getBoundingClientRect().bottom;
    const delta = Math.min(top - header - 8, Math.max(0, bottom - innerHeight + 12));
    if (delta) window.scrollBy(0, delta);
  });
  narrow.addEventListener('change', render);
  document.addEventListener('localechange', render);
  document.addEventListener('visibilitychange', () => {
    if (document.hidden && playing) seek(step, false, elapsed);
  });
  render();
  return seek;
}
