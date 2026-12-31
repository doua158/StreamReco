import { Component, input } from '@angular/core';

@Component({
  selector: 'app-auth-shell',
  templateUrl: './auth-shell.html',
})
export class AuthShell {
  titre = input.required<string>();
  sousTitre = input('');
}
