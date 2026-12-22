/**
 * The boot screen's logo: the raygun film if it loads in time, the still PNG
 * logo if it does not.
 *
 * The film always starts silent. Its sound comes on only when the visitor
 * clicks the speaker in the page's corner (main.ts calls setSound), whatever
 * they chose on an earlier visit.
 */

/** How long the film has to load, counted from when the page was opened. */
const FILM_DEADLINE_MS = 5000;
/** A film that has stopped moving for this long is given up on. */
const STALL_MS = 3000;
/** The still logo's time on screen: most of one pulse, so it is seen lit. */
const LOGO_MS = 1500;

declare global {
  interface Window {
    /** The film's download, started by the inline script in index.html. */
    introFilm?: Promise<Blob | null>;
  }
}

export class Intro {
  /** True while the film is on screen, so the speaker button is the film's. */
  playing = false;
  private film = document.getElementById('intro-film') as HTMLVideoElement | null;
  private root = document.getElementById('preloader');

  /** Turn the film's sound on or off. */
  setSound(on: boolean): void {
    if (this.film) this.film.muted = !on;
  }

  /** Resolves when the logo has had its moment and the site may come in. */
  async run(): Promise<void> {
    if (this.film && (await this.loaded(this.film)) && (await this.play(this.film))) return;
    this.root?.classList.add('show-logo');
    await new Promise(resolve => window.setTimeout(resolve, LOGO_MS));
  }

  /**
   * True once the whole film is here, false if that takes too long. The whole
   * file, not `canplaythrough`: that is the browser's guess, and on a slow line
   * it guessed wrong and the film froze halfway.
   */
  private async loaded(film: HTMLVideoElement): Promise<boolean> {
    // Not set: the inline script in index.html saw reduced motion or data saver.
    if (!window.introFilm) return false;
    const late = new Promise<null>(resolve => {
      const left = Math.max(0, FILM_DEADLINE_MS - performance.now());
      // the short second wait lets a film that did arrive in time through when
      // the page was too busy to say so
      window.setTimeout(() => window.setTimeout(() => resolve(null), 250), left);
    });
    const file = await Promise.race([window.introFilm, late]);
    if (!file) return false;
    film.src = URL.createObjectURL(file);
    return true;
  }

  /** Plays the film. True if it ended or was skipped, false if it broke. */
  private async play(film: HTMLVideoElement): Promise<boolean> {
    film.muted = true;
    try {
      await film.play();
    } catch {
      return false; // autoplay refused, as in a phone's low power mode
    }
    this.playing = true;
    this.root?.classList.add('show-film');

    const finished = await new Promise<boolean>(resolve => {
      film.addEventListener('ended', () => resolve(true), { once: true });
      film.addEventListener('error', () => resolve(false), { once: true });

      // A click or tap anywhere but the speaker skips it, and so do these keys.
      this.root?.addEventListener('click', () => resolve(true), { once: true });
      const onKey = (e: KeyboardEvent) => {
        if ((e.target as HTMLElement | null)?.id === 'audio-toggle' && e.key !== 'Escape') return;
        if (!['Escape', 'Enter', ' '].includes(e.key)) return;
        e.preventDefault();
        resolve(true);
      };
      document.addEventListener('keydown', onKey);

      let last = -1;
      let moved = performance.now();
      const watch = window.setInterval(() => {
        if (film.currentTime !== last || document.hidden) {
          last = film.currentTime;
          moved = performance.now();
        } else if (performance.now() - moved > STALL_MS) {
          resolve(false);
        }
      }, 250);
      this.cleanUp = () => {
        window.clearInterval(watch);
        document.removeEventListener('keydown', onKey);
      };
    });

    this.cleanUp();
    this.playing = false;
    this.root?.classList.remove('show-film');
    this.fadeOut(film);
    return finished;
  }

  private cleanUp: () => void = () => {};

  /** Let a skipped film's sound go with its picture instead of cutting it. */
  private fadeOut(film: HTMLVideoElement): void {
    const from = performance.now();
    const fade = window.setInterval(() => {
      film.volume = Math.max(0, 1 - (performance.now() - from) / 400);
      if (film.volume === 0) {
        window.clearInterval(fade);
        film.pause();
      }
    }, 40);
  }
}
