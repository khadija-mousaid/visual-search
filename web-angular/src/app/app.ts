import { Component, signal } from '@angular/core';
import { RechercheComponent } from './recherche/recherche.component';
import { VisualSearchComponent } from './visual-search.component';

@Component({
  selector: 'app-root',
  imports: [VisualSearchComponent, RechercheComponent],
  template: `
    <nav>
      <button [class.active]="tab() === 'image'" (click)="tab.set('image')">Recherche par image</button>
      <button [class.active]="tab() === 'text'" (click)="tab.set('text')">Recherche par texte</button>
    </nav>
    <div [hidden]="tab() !== 'image'"><app-visual-search /></div>
    <div [hidden]="tab() !== 'text'"><app-recherche /></div>
  `,
  styles: `
    nav { display: flex; gap: 8px; padding: 12px; font-family: 'Segoe UI', sans-serif; }
    button { padding: 8px 16px; border: 1px solid #0f6e66; border-radius: 8px; background: #fff; cursor: pointer; }
    .active { background: #0f6e66; color: #fff; }
  `,
})
export class App {
  readonly tab = signal<'image' | 'text'>('image');
}
