import { Injectable, inject } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';

export interface Producto {
  id?: number;
  nombre: string;
  categoria: string;
  precio: number;
  stock: number;
}

export interface ResumenCategoria {
  categoria: string;
  total_productos: number;
  unidades_totales: number;
  valor_categoria: number;
}

export interface ResumenInventario {
  total_productos: number;
  valor_inventario: number;
  productos_stock_bajo: number;
  por_categoria: ResumenCategoria[];
}

@Injectable({
  providedIn: 'root',
})
export class ProductosService {
  private http = inject(HttpClient);
  private apiUrl = 'http://127.0.0.1:8000';

  obtenerTodos(): Observable<Producto[]> {
    return this.http.get<Producto[]>(`${this.apiUrl}/productos`);
  }

  buscarPorNombre(nombre: string): Observable<Producto[]> {
    const params = new HttpParams().set('nombre', nombre);
    return this.http.get<Producto[]>(`${this.apiUrl}/productos/buscar`, { params });
  }

  obtenerStockBajo(): Observable<Producto[]> {
    return this.http.get<Producto[]>(`${this.apiUrl}/productos/stock-bajo`);
  }

  obtenerResumen(): Observable<ResumenInventario> {
    return this.http.get<ResumenInventario>(`${this.apiUrl}/inventario/resumen`);
  }

  crearProducto(producto: Producto): Observable<Producto> {
    return this.http.post<Producto>(`${this.apiUrl}/productos`, producto);
  }

  actualizarProducto(id: number, producto: Producto): Observable<Producto> {
    return this.http.put<Producto>(`${this.apiUrl}/productos/${id}`, producto);
  }

  eliminarProducto(id: number): Observable<{ mensaje: string }> {
    return this.http.delete<{ mensaje: string }>(`${this.apiUrl}/productos/${id}`);
  }
}