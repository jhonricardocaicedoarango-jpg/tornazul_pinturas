// SweetAlert2 se carga como <script> clásico en footer.html y deja "Swal" global.
// Solo se declara lo que se usa, para tener tipado sin instalar el paquete.
interface SwalResultado {
  isConfirmed: boolean;
}

interface SwalOpciones {
  title?: string;
  text?: string;
  html?: string;
  icon?: 'success' | 'error' | 'warning' | 'info' | 'question';
  showCancelButton?: boolean;
  confirmButtonText?: string;
  cancelButtonText?: string;
  confirmButtonColor?: string;
}

declare const Swal: {
  fire(opciones: SwalOpciones): Promise<SwalResultado>;
};
