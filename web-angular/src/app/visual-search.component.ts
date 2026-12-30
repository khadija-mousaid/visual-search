import { DecimalPipe } from '@angular/common';
import { HttpErrorResponse } from '@angular/common/http';
import { Component, inject, signal } from '@angular/core';
import { Subscription } from 'rxjs';
import { SimilarProduct, VisualSearchService } from './visual-search.service';

@Component({
  selector: 'app-visual-search',
  imports: [DecimalPipe],
  template: `
    <header><h1>Recherche visuelle</h1><p>Trouvez un produit à partir d’une photo.</p></header>
    <main>
      <aside>
        <label class="drop" [class.over]="over()" (dragover)="drag($event, true)"
               (dragleave)="over.set(false)" (drop)="drop($event)">
          @if (preview()) {
            <img [src]="preview()" alt="Votre image" />
            <span>Changer d’image</span>
          } @else {
            <strong>Déposez une image ici</strong>
            <span>ou cliquez pour la choisir (JPEG, PNG, WEBP, 10 Mo max.)</span>
          }
          <input type="file" accept="image/jpeg,image/png,image/webp" (change)="pick($event)" />
        </label>
        <label class="field">Catégorie
          <select (change)="onCategory($event)">
            <option value="">Toutes les catégories</option>
            @for (name of categories(); track name) {
              <option [value]="name">{{ name.replaceAll('_', ' ') }}</option>
            }
          </select>
        </label>
      </aside>
      <section aria-live="polite">
        @if (error()) { <p class="message error">{{ error() }}</p> }
        @else if (loading()) { <p class="message">Recherche en cours…</p> }
        @else if (!results().length) { <p class="message">Les produits proches de votre image s’afficheront ici.</p> }
        @else { <h2>Du plus proche au moins proche</h2> }
        <div class="grid">
          @for (product of results(); track product.externalId; let first = $first) {
            <article [class.first]="first">
              <img [src]="product.imageUrl" [alt]="product.title" />
              <h3 [title]="product.title">{{ product.title }}</h3>
              <p>{{ product.category.replaceAll('_', ' ') }}</p>
              <p class="score">Similarité {{ product.similarity | number: '1.3-3' }}</p>
            </article>
          }
        </div>
      </section>
    </main>
  `,
  styles: `
    :host { display: block; min-height: 100vh; background: #eef4f3; color: #102a2a; font-family: 'Segoe UI', sans-serif; }
    header { background: #102a2a; color: #fff; padding: 20px 32px; }
    h1, header p { margin: 0; }
    main { display: grid; grid-template-columns: 300px 1fr; gap: 32px; padding: 32px; max-width: 1200px; margin: auto; }
    aside { display: grid; gap: 16px; align-content: start; }
    .drop { display: grid; place-content: center; justify-items: center; gap: 8px; min-height: 280px; padding: 16px;
            text-align: center; border: 2px dashed #0f6e66; border-radius: 16px; background: #fff; cursor: pointer; }
    .drop.over, .drop:focus-within { background: #d5ebe8; outline: 3px solid #e8a33d; }
    .drop img { max-width: 100%; max-height: 260px; object-fit: contain; }
    .drop input { position: absolute; opacity: 0; width: 1px; height: 1px; }
    .field { display: grid; gap: 6px; font-weight: 600; }
    select { padding: 10px; border-radius: 8px; border: 1px solid #9bb8b4; font: inherit; }
    h2 { font-size: 18px; margin-top: 0; }
    .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(180px, 1fr)); gap: 16px; }
    article { background: #fff; border-radius: 12px; padding: 12px; }
    article.first { outline: 3px solid #0f6e66; }
    article img { width: 100%; height: 180px; object-fit: contain; }
    h3 { font-size: 14px; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
    article p { margin: 4px 0; font-size: 13px; color: #4a6361; }
    article .score { color: #0f6e66; font-weight: 600; }
    .message { padding: 48px 16px; text-align: center; }
    .error { color: #a4161a; }
    @media (max-width: 760px) { main { grid-template-columns: 1fr; padding: 16px; } }
  `,
})
export class VisualSearchComponent {
  private readonly service = inject(VisualSearchService);
  private file: File | null = null;
  private category = '';
  private request?: Subscription;

  readonly categories = signal<string[]>([]);
  readonly results = signal<SimilarProduct[]>([]);
  readonly preview = signal('');
  readonly loading = signal(false);
  readonly error = signal('');
  readonly over = signal(false);

  constructor() {
    this.service.getCategories().subscribe({
      next: (names) => this.categories.set(names),
      error: () => this.error.set('Serveur inaccessible : démarrez Spring Boot puis rechargez la page.'),
    });
  }

  pick(event: Event) {
    this.use((event.target as HTMLInputElement).files?.[0]);
  }

  drag(event: DragEvent, over: boolean) {
    event.preventDefault(); // Required to allow a drop
    this.over.set(over);
  }

  drop(event: DragEvent) {
    this.drag(event, false);
    this.use(event.dataTransfer?.files[0]);
  }

  onCategory(event: Event) {
    this.category = (event.target as HTMLSelectElement).value;
    this.search();
  }

  /** Check the file in the browser before sending it. */
  private use(file?: File) {
    if (!file) return;
    if (!['image/jpeg', 'image/png', 'image/webp'].includes(file.type) || file.size > 10 * 1024 * 1024) {
      this.error.set('Choisissez une image JPEG, PNG ou WEBP de 10 Mo maximum.');
      return;
    }
    this.file = file;
    URL.revokeObjectURL(this.preview());
    this.preview.set(URL.createObjectURL(file));
    this.search();
  }

  private search() {
    if (!this.file) return;
    this.request?.unsubscribe();
    this.loading.set(true);
    this.error.set('');
    this.results.set([]);
    this.request = this.service.search(this.file, this.category).subscribe({
      next: (products) => {
        this.results.set(products);
        this.loading.set(false);
      },
      error: (response: HttpErrorResponse) => {
        this.error.set(response.error?.detail ?? `La recherche a échoué (erreur ${response.status}).`);
        this.loading.set(false);
      },
    });
  }
}
