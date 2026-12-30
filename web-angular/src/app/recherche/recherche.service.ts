import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

export interface Resultat {
  id: string;
  nom: string;
  description: string;
  score: number;
  imageUrl: string;
}

@Injectable({ providedIn: 'root' })
export class RechercheService {
  private http = inject(HttpClient);
  private url = '/api';

  rechercher(q: string, category: string): Observable<Resultat[]> {
    return this.http.get<Resultat[]>(`${this.url}/recherche`, { params: { q, category, k: 5 } });
  }
}
