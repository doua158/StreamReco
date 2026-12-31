import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { Component, computed, DestroyRef, ElementRef, inject, signal, viewChild } from '@angular/core';
import { Router } from '@angular/router';
import { Subscription } from 'rxjs';
import { AuthService } from '../auth/auth.service';

interface FilmApi {
  id: number;
  titre: string;
  genres: string[];
  note: number | null;
  affiche: string | null;
}

interface Film {
  rang: number;
  cle: string;
  titre: string;
  annee: string;
  genres: string[];
  teinte: number;
  note: number | null;
  affiche: string | null;
  nouveau: boolean;
}

const FRANCAIS: Record<string, string> = {
  Adventure: 'Aventure', Animation: 'Animation', Children: 'Jeunesse', Comedy: 'Comédie',
  Documentary: 'Documentaire', Drama: 'Drame', Fantasy: 'Fantastique', Horror: 'Horreur',
  Musical: 'Comédie musicale', Mystery: 'Mystère', Romance: 'Romance', War: 'Guerre',
};

function lireFavoris(): Film[] {
  try {
    return JSON.parse(localStorage.getItem('favoris') ?? '[]');
  } catch {
    return [];
  }
}

/** "Godfather, The (1972)" devient le titre "The Godfather" et l'année 1972. */
export function lireTitre(brut: string) {
  const morceaux = brut.trim().match(/^(.*?)(?:\s*\((\d{4})\))?$/);
  const titre = (morceaux?.[1] ?? brut).replace(/^(.*), (The|A|An)\b/, '$2 $1');
  return { titre, annee: morceaux?.[2] ?? '' };
}

function teinte(genre: string) {
  return [...genre].reduce((total, lettre) => total + lettre.charCodeAt(0) * 7, 0) % 360;
}

@Component({
  selector: 'app-dashboard',
  templateUrl: './dashboard.html',
})
export class Dashboard {
  private http = inject(HttpClient);
  private auth = inject(AuthService);
  private router = inject(Router);
  private requete?: Subscription;
  private minuteur?: ReturnType<typeof setInterval>;

  utilisateur = signal(1);
  films = signal<Film[]>([]);
  filtre = signal('');
  erreur = signal('');
  chargement = signal(false);
  enDirect = signal(false);

  vue = signal<'accueil' | 'liste'>('accueil');
  recherche = signal('');
  favoris = signal<Film[]>(lireFavoris());
  clair = signal(false);

  affiches = computed(() => (this.vue() === 'liste' ? this.favoris() : this.films()));
  genres = computed(() => [...new Set(this.affiches().flatMap((f) => f.genres))].sort());
  visibles = computed(() => {
    const texte = this.recherche().trim().toLowerCase();
    return this.affiches().filter(
      (f) =>
        (!this.filtre() || f.genres.includes(this.filtre())) &&
        f.titre.toLowerCase().includes(texte),
    );
  });
  nouveaux = computed(() => this.films().filter((f) => f.nouveau).length);
  // Le film n° 1 est mis en avant, sauf pendant une recherche ou un filtre.
  vedette = computed(() =>
    this.vue() === 'accueil' && !this.filtre() && !this.recherche().trim()
      ? this.films()[0]
      : undefined,
  );

  // Part de chaque genre parmi les films recommandés (les 5 premiers).
  repartition = computed(() => {
    const films = this.films();
    const compte = new Map<string, number>();
    for (const genre of films.flatMap((f) => f.genres)) {
      compte.set(genre, (compte.get(genre) ?? 0) + 1);
    }
    return [...compte]
      .sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]))
      .slice(0, 5)
      .map(([genre, nombre]) => ({ genre, nombre, pourcent: (100 * nombre) / films.length }));
  });

  fiche = signal<Film | null>(null);
  private boite = viewChild.required<ElementRef<HTMLDialogElement>>('boite');

  constructor() {
    inject(DestroyRef).onDestroy(() => clearInterval(this.minuteur));
    this.charger();
  }

  choisir(valeur: number | string) {
    const id = Math.trunc(Number(valeur));
    if (id < 1) return;
    this.utilisateur.set(id);
    this.films.set([]);
    this.filtre.set('');
    this.charger();
  }

  montrer(vue: 'accueil' | 'liste') {
    this.vue.set(vue);
    this.filtre.set('');
  }

  estFavori(film: Film) {
    return this.favoris().some((f) => f.cle === film.cle);
  }

  basculerFavori(film: Film) {
    this.favoris.update((liste) =>
      this.estFavori(film)
        ? liste.filter((f) => f.cle !== film.cle)
        : [...liste, { ...film, nouveau: false }],
    );
    try {
      localStorage.setItem('favoris', JSON.stringify(this.favoris()));
    } catch {
      // stockage indisponible : la liste reste en mémoire
    }
  }

  bandeAnnonce(film: Film) {
    const texte = encodeURIComponent(`${film.titre} ${film.annee} bande annonce`);
    return `https://www.youtube.com/results?search_query=${texte}`;
  }

  ouvrir(film: Film) {
    this.fiche.set(film);
    this.boite().nativeElement.showModal();
  }

  fermer() {
    this.boite().nativeElement.close();
  }

  auHasard() {
    this.choisir(1 + Math.floor(Math.random() * 610));
  }

  basculerDirect() {
    this.enDirect.update((actif) => !actif);
    clearInterval(this.minuteur);
    if (this.enDirect()) {
      this.minuteur = setInterval(() => this.charger(), 4000);
    }
  }

  deconnexion() {
    this.auth.deconnecter();
    this.router.navigateByUrl('/login');
  }

  charger() {
    this.requete?.unsubscribe();
    this.erreur.set('');
    this.chargement.set(true);
    this.requete = this.http
      .get<{ films: FilmApi[] }>(`/api/recommendations/${this.utilisateur()}`)
      .subscribe({
        next: (reponse) => this.afficher(reponse.films),
        error: (e: HttpErrorResponse) => {
          this.films.set([]);
          this.chargement.set(false);
          this.erreur.set(e.status === 404 ? 'Utilisateur inconnu' : 'Le serveur ne répond pas');
        },
      });
  }

  private afficher(recus: FilmApi[]) {
    this.chargement.set(false);
    const avant = this.films().map((f) => f.cle);
    // Même liste : on ne touche à rien, les badges « nouveau » restent visibles.
    if (avant.join('|') === recus.map((f) => f.titre).join('|')) return;

    this.films.set(
      recus.map((f, i) => ({
        rang: i + 1,
        cle: f.titre,
        ...lireTitre(f.titre),
        genres: f.genres.map((g) => FRANCAIS[g] ?? g),
        note: f.note,
        affiche: f.affiche,
        teinte: teinte(f.genres[0] ?? ''),
        nouveau: avant.length > 0 && !avant.includes(f.titre),
      })),
    );
  }
}
