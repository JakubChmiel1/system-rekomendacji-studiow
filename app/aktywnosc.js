// Zdarzenia służą wyłącznie resetowaniu zegara. Nie odczytujemy treści pól.
export default function (component) {
  const { data, setTriggerValue } = component;
  if (!data.aktywne) return;

  let ostatniaAktywnosc = performance.now();
  let wyslano = false;
  const reset = () => { ostatniaAktywnosc = performance.now(); };
  const sprawdz = () => {
    if (document.visibilityState !== "visible" || wyslano) return;
    const sekundy = (performance.now() - ostatniaAktywnosc) / 1000;
    if (sekundy >= data.sekundy) {
      wyslano = true;
      setTriggerValue("bezczynnosc", { sekundy });
    }
  };
  const zdarzenia = ["input", "keydown", "pointerdown", "pointermove", "scroll", "focusin"];
  zdarzenia.forEach((name) => document.addEventListener(name, reset, { capture: true, passive: true }));
  document.addEventListener("visibilitychange", reset);
  const timer = setInterval(sprawdz, 1000);
  return () => {
    clearInterval(timer);
    zdarzenia.forEach((name) => document.removeEventListener(name, reset, true));
    document.removeEventListener("visibilitychange", reset);
  };
}
