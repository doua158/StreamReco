import { HttpInterceptorFn } from '@angular/common/http';
import { inject } from '@angular/core';
import { AuthService } from './auth.service';

/** Ajoute le JWT sur les appels à notre API ; laisse les autres requêtes intactes. */
export const authInterceptor: HttpInterceptorFn = (req, next) => {
  const jeton = inject(AuthService).jeton();
  if (!jeton || !req.url.startsWith('/api')) return next(req);
  return next(req.clone({ setHeaders: { Authorization: `Bearer ${jeton}` } }));
};
