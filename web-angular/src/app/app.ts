import { DecimalPipe } from '@angular/common';
import { HttpErrorResponse } from '@angular/common/http';
import { Component, inject, signal } from '@angular/core';
import { Subscription } from 'rxjs';

import { SimilarProduct, VisualSearchService } from './visual-search.service';

@Component({
  selector: 'app-root',
  imports: [DecimalPipe],
  template: `
    <main>
      <h1>Recherche visuelle de produits</h1>

      <div class="controls">
        <input type="file" accept="image/jpeg,image/png,image/webp" (change)="onFile($event)" />
        <select (change)="onCategory($event)">
          <option value="">Toutes les catégories</option>
          @for (name of categories(); track name) {
            <option [value]="name">{{ name.replaceAll('_', ' ') }}</option>
          }
        </select>
      </div>

      @if (preview()) {
        <img class="preview" [src]="preview()" alt="Image envoyée" />
      }
      @if (loading()) { <p>Recherche en cours…</p> }
      @if (error()) { <p class="error">{{ error() }}</p> }

      <section>
        @for (product of results(); track product.externalId) {
          <article>
            <img [src]="product.imageUrl" [alt]="product.title" />
            <h2>{{ product.title }}</h2>
            <p>{{ product.category.replaceAll('_', ' ') }}</p>
            <p>Similarité : {{ product.similarity | number: '1.3-3' }}</p>
          </article>
        }
      </section>
    </main>
  `,
  styles: `
    main { max-width: 1100px; margin: 0 auto; padding: 24px; font-family: sans-serif; }
    .controls { display: flex; flex-wrap: wrap; gap: 16px; margin-bottom: 16px; }
    .preview { max-width: 220px; max-height: 220px; }
    .error { color: #b00020; }
    section { display: grid; grid-template-columns: repeat(auto-fill, minmax(190px, 1fr)); gap: 16px; }
    article { border: 1px solid #ddd; border-radius: 8px; padding: 12px; }
    article img { width: 100%; height: 180px; object-fit: contain; }
    h2 { font-size: 14px; }
    article p { font-size: 13px; color: #555; }
  `,
})
export class App {
  private readonly service = inject(VisualSearchService);
  private file: File | null = null;
  private category = '';
  private request?: Subscription;

  readonly categories = signal<string[]>([]);
  readonly results = signal<SimilarProduct[]>([]);
  readonly preview = signal('');
  readonly loading = signal(false);
  readonly error = signal('');

  constructor() {
    this.service.getCategories().subscribe({
      next: (names) => this.categories.set(names),
      error: () => this.error.set('Impossible de charger les catégories.'),
    });
  }

  onFile(event: Event) {
    const file = (event.target as HTMLInputElement).files?.[0];
    if (!file) return;
    this.file = file;
    URL.revokeObjectURL(this.preview());
    this.preview.set(URL.createObjectURL(file));
    this.search();
  }

  onCategory(event: Event) {
    this.category = (event.target as HTMLSelectElement).value;
    this.search();
  }

  private search() {
    if (!this.file) return;
    this.request?.unsubscribe(); // Ignore the answer of a previous search
    this.loading.set(true);
    this.error.set('');
    this.results.set([]);

    this.request = this.service.search(this.file, this.category).subscribe({
      next: (products) => {
        this.results.set(products);
        this.loading.set(false);
      },
      error: (response: HttpErrorResponse) => {
        this.error.set(response.error?.detail ?? `Erreur ${response.status}`);
        this.loading.set(false);
      },
    });
  }
}
