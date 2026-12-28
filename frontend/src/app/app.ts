import { HttpClient } from '@angular/common/http';
import { Component, inject, signal } from '@angular/core';

@Component({
  selector: 'app-root',
  template: `
    <main>
      <h1>StreamReco</h1>
      <p>Choisis un utilisateur pour voir ses 10 films recommandés.</p>

      <input #numero type="number" min="1" value="1" (keyup.enter)="chercher(numero.value)" />
      <button (click)="chercher(numero.value)">Voir les films</button>

      @if (erreur()) {
        <p class="erreur">{{ erreur() }}</p>
      }

      <ol>
        @for (film of films(); track film) {
          <li>{{ film }}</li>
        }
      </ol>
    </main>
  `,
  styles: `
    main { max-width: 500px; margin: 40px auto; font-family: sans-serif; }
    input { width: 80px; padding: 8px; margin-right: 8px; }
    button { padding: 8px 16px; cursor: pointer; }
    li { padding: 4px 0; }
    .erreur { color: crimson; }
  `,
})
export class App {
  private http = inject(HttpClient);
  films = signal<string[]>([]);
  erreur = signal('');

  chercher(id: string) {
    this.films.set([]);
    this.erreur.set('');
    this.http.get<{ films: string[] }>(`/api/recommendations/${id}`).subscribe({
      next: (reponse) => this.films.set(reponse.films),
      error: (e) =>
        this.erreur.set(e.status === 404 ? 'Utilisateur inconnu' : 'Le serveur ne répond pas'),
    });
  }
}