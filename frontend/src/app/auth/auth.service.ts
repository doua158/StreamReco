import { HttpClient } from '@angular/common/http';
import { Injectable, computed, inject, signal } from '@angular/core';
import { tap } from 'rxjs';

export interface Credentials {
  email: string;
  password: string;
}

interface TokenResponse {
  token: string;
}

const CLE_JETON = 'streamreco_jwt';

function lireJeton(): string | null {
  try {
    return localStorage.getItem(CLE_JETON);
  } catch {
    return null;
  }
}

function ecrireJeton(jeton: string | null) {
  try {
    if (jeton) localStorage.setItem(CLE_JETON, jeton);
    else localStorage.removeItem(CLE_JETON);
  } catch {
    // stockage indisponible : la session ne survit pas à un rechargement
  }
}

@Injectable({ providedIn: 'root' })
export class AuthService {
  private http = inject(HttpClient);

  jeton = signal<string | null>(lireJeton());
  connecte = computed(() => this.jeton() !== null);

  connecter(identifiants: Credentials) {
    return this.http
      .post<TokenResponse>('/api/auth/login', identifiants)
      .pipe(tap((reponse) => this.definir(reponse.token)));
  }

  inscrire(identifiants: Credentials) {
    return this.http
      .post<TokenResponse>('/api/auth/register', identifiants)
      .pipe(tap((reponse) => this.definir(reponse.token)));
  }

  deconnecter() {
    this.definir(null);
  }

  private definir(jeton: string | null) {
    ecrireJeton(jeton);
    this.jeton.set(jeton);
  }
}
