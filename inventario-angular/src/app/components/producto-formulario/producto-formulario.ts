import { Component, EventEmitter, Input, OnChanges, Output } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Producto } from '../../services/productos';

@Component({
  selector: 'app-producto-formulario',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './producto-formulario.html',
  styleUrl: './producto-formulario.css',
})
export class ProductoFormulario implements OnChanges {
  @Input() productoEditar: Producto | null = null;
  @Output() guardar = new EventEmitter<Producto>();
  @Output() cancelar = new EventEmitter<void>();

  categorias: string[] = [
    'Computadoras',
    'Periféricos',
    'Almacenamiento',
    'Redes',
    'Accesorios',
  ];

  formulario: Producto = {
    nombre: '',
    categoria: 'Computadoras',
    precio: 0,
    stock: 0,
  };

  errorLocal: string = '';

  ngOnChanges(): void {
    this.errorLocal = '';
    if (this.productoEditar) {
      this.formulario = { ...this.productoEditar };
    } else {
      this.limpiarFormulario();
    }
  }

  enviarFormulario(): void {
    this.errorLocal = '';

    if (!this.formulario.nombre || !this.formulario.nombre.trim()) {
      this.errorLocal = 'El nombre del producto es obligatorio.';
      return;
    }
    if (this.formulario.precio === null || this.formulario.precio <= 0) {
      this.errorLocal = 'El precio debe ser un número mayor a 0.';
      return;
    }
    if (this.formulario.stock === null || this.formulario.stock < 0 || !Number.isInteger(this.formulario.stock)) {
      this.errorLocal = 'El stock debe ser un número entero mayor o igual a 0.';
      return;
    }

    this.guardar.emit({
      ...this.formulario,
      nombre: this.formulario.nombre.trim(),
    });
  }

  cancelarEdicion(): void {
    this.limpiarFormulario();
    this.cancelar.emit();
  }

  limpiarFormulario(): void {
    this.formulario = {
      nombre: '',
      categoria: 'Computadoras',
      precio: 0,
      stock: 0,
    };
    this.errorLocal = '';
  }
}