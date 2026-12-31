import { HttpErrorResponse } from '@angular/common/http';
import { Component, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { AuthShell } from './auth-shell';
import { AuthService } from './auth.service';

@Component({
  selector: 'app-register',
  imports: [FormsModule, RouterLink, AuthShell],
  templateUrl: './register.html',
})
export class Register {
  private auth = inject(AuthService);
  private router = inject(Router);

  email = signal('');
  motDePasse = signal('');
  erreur = signal('');
  envoi = signal(false);

  valider() {
    this.erreur.set('');
    if (this.motDePasse().length < 8) {
      this.erreur.set('Le mot de passe doit faire au moins 8 caractères');
      return;
    }
    this.envoi.set(true);
    this.auth.inscrire({ email: this.email(), password: this.motDePasse() }).subscribe({
      next: () => this.router.navigateByUrl('/'),
      error: (e: HttpErrorResponse) => {
        this.envoi.set(false);
        this.erreur.set(e.status === 409 ? 'Cet email est déjà utilisé' : 'Le serveur ne répond pas');
      },
    });
  }
}
