import { Component, OnInit, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import {
  Producto,
  ProductosService,
  ResumenInventario,
} from '../../services/productos';
import { Dashboard } from '../../components/dashboard/dashboard';
import { ProductoFormulario } from '../../components/producto-formulario/producto-formulario';

@Component({
  selector: 'app-productos',
  standalone: true,
  imports: [CommonModule, FormsModule, Dashboard, ProductoFormulario],
  templateUrl: './productos.html',
  styleUrl: './productos.css',
})
export class Productos implements OnInit {
  private productosService = inject(ProductosService);

  productos: Producto[] = [];
  productosFiltrados: Producto[] = [];
  resumen: ResumenInventario | null = null;

  textoBusqueda: string = '';
  categoriaSeleccionada: string = 'Todas';
  soloStockBajo: boolean = false;

  categorias: string[] = [
    'Todas',
    'Computadoras',
    'Periféricos',
    'Almacenamiento',
    'Redes',
    'Accesorios',
  ];

  productoEnEdicion: Producto | null = null;
  mensajeExito: string = '';
  mensajeError: string = '';

  ngOnInit(): void {
    this.cargarTodo();
  }

  cargarTodo(): void {
    this.productosService.obtenerTodos().subscribe({
      next: (datos) => {
        this.productos = datos;
        this.aplicarFiltrosLocales();
      },
      error: () => {
        this.mostrarError('No se pudo conectar con el servidor FastAPI en http://127.0.0.1:8000.');
      },
    });

    this.productosService.obtenerResumen().subscribe({
      next: (res) => (this.resumen = res),
    });
  }

  buscarPorNombre(): void {
    const termino = this.textoBusqueda.trim();
    if (!termino) {
      this.cargarTodo();
      return;
    }

    this.productosService.buscarPorNombre(termino).subscribe({
      next: (resultados) => {
        this.productos = resultados;
        this.aplicarFiltrosLocales();
      },
      error: () => this.mostrarError('Error al buscar productos por nombre.'),
    });
  }

  alternarStockBajo(): void {
    this.soloStockBajo = !this.soloStockBajo;
    if (this.soloStockBajo) {
      this.productosService.obtenerStockBajo().subscribe({
        next: (datos) => {
          this.productos = datos;
          this.aplicarFiltrosLocales();
        },
      });
    } else {
      this.cargarTodo();
    }
  }

  aplicarFiltrosLocales(): void {
    if (this.categoriaSeleccionada === 'Todas') {
      this.productosFiltrados = [...this.productos];
    } else {
      this.productosFiltrados = this.productos.filter(
        (p) => p.categoria === this.categoriaSeleccionada
      );
    }
  }

  limpiarFiltros(): void {
    this.textoBusqueda = '';
    this.categoriaSeleccionada = 'Todas';
    this.soloStockBajo = false;
    this.cargarTodo();
  }

  guardarProducto(producto: Producto): void {
    if (producto.id) {
      this.productosService.actualizarProducto(producto.id, producto).subscribe({
        next: () => {
          this.mostrarExito(`Producto "${producto.nombre}" actualizado correctamente.`);
          this.productoEnEdicion = null;
          this.cargarTodo();
        },
        error: (err) => {
          this.mostrarError(err.error?.detail || 'Error al actualizar el producto.');
        },
      });
    } else {
      this.productosService.crearProducto(producto).subscribe({
        next: (creado) => {
          this.mostrarExito(`Producto "${creado.nombre}" creado con ID #${creado.id}.`);
          this.cargarTodo();
        },
        error: (err) => {
          this.mostrarError(err.error?.detail || 'Error de validación al crear el producto.');
        },
      });
    }
  }

  seleccionarParaEditar(producto: Producto): void {
    this.productoEnEdicion = { ...producto };
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  confirmarYEliminar(producto: Producto): void {
    if (!producto.id) return;

    const confirmado = window.confirm(
      `¿Estás segura de que deseas eliminar "${producto.nombre}" (ID #${producto.id})?`
    );

    if (confirmado) {
      this.productosService.eliminarProducto(producto.id).subscribe({
        next: (resp) => {
          this.mostrarExito(resp.mensaje);
          if (this.productoEnEdicion?.id === producto.id) {
            this.productoEnEdicion = null;
          }
          this.cargarTodo();
        },
        error: (err) => {
          this.mostrarError(err.error?.detail || 'No se pudo eliminar el producto.');
        },
      });
    }
  }

  private mostrarExito(texto: string): void {
    this.mensajeExito = texto;
    this.mensajeError = '';
    setTimeout(() => (this.mensajeExito = ''), 4000);
  }

  private mostrarError(texto: string): void {
    this.mensajeError = texto;
    this.mensajeExito = '';
  }
}