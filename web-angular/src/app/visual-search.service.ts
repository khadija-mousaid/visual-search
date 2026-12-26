import { HttpClient, HttpParams } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';

export interface SimilarProduct {
  externalId: string;
  title: string;
  category: string;
  similarity: number;
  imageUrl: string;
}

/** Talks to Spring Boot only, never directly to FastAPI. */
@Injectable({ providedIn: 'root' })
export class VisualSearchService {
  private readonly http = inject(HttpClient);

  getCategories() {
    return this.http.get<string[]>('/api/categories');
  }

  search(file: File, category: string) {
    const form = new FormData();
    form.append('file', file);
    const params = new HttpParams().set('category', category);
    return this.http.post<SimilarProduct[]>('/api/visual-search', form, { params });
  }
}
