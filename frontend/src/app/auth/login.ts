import { HttpErrorResponse } from '@angular/common/http';
import { Component, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { AuthShell } from './auth-shell';
import { AuthService, Credentials } from './auth.service';

// Doit rester aligné avec DEMO_PASSWORD dans .env (voir docker-compose.yml).
const DEMO: Credentials = { email: 'demo@streamreco.local', password: 'demo1234' };

@Component({
  selector: 'app-login',
  imports: [FormsModule, RouterLink, AuthShell],
  templateUrl: './login.html',
})
export class Login {
  private auth = inject(AuthService);
  private router = inject(Router);

  email = signal('');
  motDePasse = signal('');
  erreur = signal('');
  envoi = signal(false);

  valider() {
    this.connecter({ email: this.email(), password: this.motDePasse() });
  }

  essayerDemo() {
    this.connecter(DEMO);
  }

  private connecter(identifiants: Credentials) {
    this.erreur.set('');
    this.envoi.set(true);
    this.auth.connecter(identifiants).subscribe({
      next: () => this.router.navigateByUrl('/'),
      error: (e: HttpErrorResponse) => {
        this.envoi.set(false);
        this.erreur.set(e.status === 401 ? 'Email ou mot de passe incorrect' : 'Le serveur ne répond pas');
      },
    });
  }
}
