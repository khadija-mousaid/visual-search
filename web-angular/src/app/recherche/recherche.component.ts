import { DecimalPipe } from '@angular/common';
import { Component, inject, signal } from '@angular/core';
import { VisualSearchService } from '../visual-search.service';
import { RechercheService, Resultat } from './recherche.service';

@Component({
  selector: 'app-recherche',
  imports: [DecimalPipe],
  template: `
    <h2>Recherche de produits</h2>
    <form (submit)="$event.preventDefault(); lancer(champ.value, filtre.value)">
      <input #champ type="search" placeholder="Ex. : chaussures pour courir" />
      <select #filtre (change)="lancer(champ.value, filtre.value)">
        <option value="">Toutes les catégories</option>
        @for (name of categories(); track name) {
          <option [value]="name">{{ name.replaceAll('_', ' ') }}</option>
        }
      </select>
      <button type="submit">Rechercher</button>
    </form>

    @if (chargement()) { <p>Recherche en cours…</p> }
    @if (erreur()) { <p role="alert">{{ erreur() }}</p> }

    <div class="grid">
      @for (r of resultats(); track r.id) {
        <article>
          <img [src]="r.imageUrl" [alt]="r.nom" />
          <h3>{{ r.nom }}</h3>
          <p>{{ r.description.replaceAll('_', ' ') }}</p>
          <p>Score {{ r.score | number: '1.3-3' }}</p>
        </article>
      }
    </div>
  `,
  styles: `
    :host { display: block; max-width: 1100px; margin: auto; padding: 1rem; font-family: 'Segoe UI', sans-serif; }
    form { display: flex; flex-wrap: wrap; gap: 8px; }
    input { flex: 1; min-width: 200px; padding: .5rem; }
    select, button { padding: .5rem 1rem; }
    .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(190px, 1fr)); gap: 16px; margin-top: 16px; }
    article { border: 1px solid #ddd; border-radius: 12px; padding: 12px; font-size: 13px; }
    img { width: 100%; height: 180px; object-fit: contain; }
    h3 { font-size: 14px; }
  `,
})
export class RechercheComponent {
  private service = inject(RechercheService);
  resultats = signal<Resultat[]>([]);
  chargement = signal(false);
  erreur = signal('');

  categories = signal<string[]>([]);

  constructor() {
    inject(VisualSearchService).getCategories().subscribe((names) => this.categories.set(names));
  }

  lancer(q: string, category: string): void {
    if (!q.trim()) return;
    this.chargement.set(true);
    this.erreur.set('');
    this.service.rechercher(q, category).subscribe({
      next: (liste) => {
        this.resultats.set(liste);
        this.chargement.set(false);
      },
      error: () => {
        this.resultats.set([]);
        this.erreur.set('Le serveur de recherche ne répond pas.');
        this.chargement.set(false);
      },
    });
  }
}
