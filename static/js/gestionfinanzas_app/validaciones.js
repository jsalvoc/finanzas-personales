(function () {
    'use strict';

    const TECLAS_CONTROL = new Set([
        'Backspace', 'Delete', 'Tab', 'Escape', 'Enter',
        'ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown',
        'Home', 'End',
    ]);

    function esTeclaControlOAtajo(e) {
        return TECLAS_CONTROL.has(e.key) || e.ctrlKey || e.metaKey || e.altKey;
    }

    function aTitleCase(texto) {
        return texto
            .toLowerCase()
            .replace(/(^|[\s'-])([a-z\u00e0-\u00f6\u00f8-\u00ff])/g, function (_, sep, letra) {
                return sep + letra.toUpperCase();
            });
    }

    function formatearRut(valor) {
        const raw = valor.toUpperCase().replace(/[^0-9K]/g, '');
        if (!raw) return '';

        let limpio = '';
        for (let i = 0; i < raw.length; i++) {
            const ch = raw[i];
            if (ch === 'K') {
                if (limpio.length >= 7 && !limpio.includes('K')) {
                    limpio += 'K';
                    break;
                }
            } else if (limpio.length < 9) {
                limpio += ch;
            }
        }

        if (limpio.length <= 1) {
            return limpio;
        }

        const cuerpo = limpio.slice(0, -1).replace(/K/g, '').slice(0, 8);
        const dv = limpio.slice(-1);
        const cuerpoConPuntos = cuerpo.replace(/\B(?=(\d{3})+(?!\d))/g, '.');
        return `${cuerpoConPuntos}-${dv}`;
    }

    function formatearTelefonoChile(valor) {
        const PREFIJO = '+56 9 ';
        const soloDigitos = valor.replace(/\D/g, '');
        let digitosLocales = '';

        if (soloDigitos.startsWith('569')) {
            digitosLocales = soloDigitos.slice(3, 11);
        } else if (soloDigitos.startsWith('56') && soloDigitos.length > 2) {
            const resto = soloDigitos.slice(2);
            digitosLocales = (resto.startsWith('9') ? resto.slice(1) : resto).slice(0, 8);
        } else if (valor.startsWith(PREFIJO)) {
            digitosLocales = valor.slice(PREFIJO.length).replace(/\D/g, '').slice(0, 8);
        } else {
            digitosLocales = soloDigitos.slice(0, 8);
        }

        if (digitosLocales.length > 4) {
            return `${PREFIJO}${digitosLocales.slice(0, 4)} ${digitosLocales.slice(4)}`;
        }
        return `${PREFIJO}${digitosLocales}`;
    }

    function formatearPeriodo(valor) {
        const digitos = valor.replace(/\D/g, '').slice(0, 6);
        if (digitos.length <= 4) {
            return digitos;
        }
        const anio = digitos.slice(0, 4);
        let mes = digitos.slice(4);
        if (mes.length === 1 && parseInt(mes, 10) > 1) {
            mes = '0' + mes;
        } else if (mes.length === 2) {
            const numMes = parseInt(mes, 10);
            if (numMes === 0) mes = '01';
            else if (numMes > 12) mes = '12';
        }
        return `${anio}-${mes}`;
    }

    function limpiarCerosIzquierda(digitos) {
        if (digitos.length > 1) {
            return digitos.replace(/^0+(?=\d)/, '');
        }
        return digitos;
    }

    function sanitizarValor(input) {
        const tipo = input.dataset.validacion;
        if (!tipo) return;

        const posInicio = input.selectionStart;
        const valor = input.value;
        let nuevo = valor;

        switch (tipo) {
            case 'solo-letras': {
                const filtrado = valor
                    .replace(/[^A-Za-zÁÉÍÓÚáéíóúÑñÜü\s'-]/g, '')
                    .replace(/\s{2,}/g, ' ');
                nuevo = aTitleCase(filtrado);
                break;
            }

            case 'solo-letras-catalogo':
                nuevo = valor
                    .replace(/[^A-Za-zÁÉÍÓÚáéíóúÑñÜü\s/\-&(),.]/g, '')
                    .replace(/\s{2,}/g, ' ');
                break;

            case 'codigo':
                nuevo = valor.replace(/[^A-Za-z0-9_-]/g, '').toUpperCase();
                break;

            case 'username':
                nuevo = valor.replace(/[^A-Za-z0-9@.+_-]/g, '');
                break;

            case 'email':
                nuevo = valor.replace(/\s+/g, '').toLowerCase();
                break;

            case 'rut':
                nuevo = formatearRut(valor);
                break;

            case 'telefono':
                nuevo = formatearTelefonoChile(valor);
                break;

            case 'entero-positivo': {
                const maxDigitos = parseInt(input.dataset.maxDigits || '12', 10);
                const soloDigitos = valor.replace(/\D/g, '');
                nuevo = limpiarCerosIzquierda(soloDigitos).slice(0, maxDigitos);
                break;
            }

            case 'decimal-positivo': {
                let limpio = valor.replace(',', '.').replace(/[^0-9.]/g, '');
                const partes = limpio.split('.');
                if (partes.length > 2) {
                    limpio = partes[0] + '.' + partes.slice(1).join('');
                }
                const [entRaw, dec] = limpio.split('.');
                const ent = limpiarCerosIzquierda(entRaw || '').slice(0, 3);
                nuevo = dec !== undefined ? `${ent || '0'}.${dec.slice(0, 2)}` : ent;
                break;
            }

            case 'periodo':
                nuevo = formatearPeriodo(valor);
                break;
        }

        const maxLen = parseInt(input.getAttribute('maxlength') || '0', 10);
        if (maxLen > 0 && nuevo.length > maxLen) {
            nuevo = nuevo.slice(0, maxLen);
        }

        if (nuevo !== valor) {
            input.value = nuevo;
            if (tipo === 'solo-letras' || tipo === 'solo-letras-catalogo' || tipo === 'email') {
                if (typeof posInicio === 'number') {
                    const diff = valor.length - nuevo.length;
                    const nuevaPos = Math.max(0, posInicio - diff);
                    try {
                        input.setSelectionRange(nuevaPos, nuevaPos);
                    } catch (_) {}
                }
            }
        }
    }

    document.addEventListener('DOMContentLoaded', function () {
        const campos = document.querySelectorAll('[data-validacion]');

        campos.forEach(function (input) {
            const tipo = input.dataset.validacion;

            if (tipo === 'telefono') {
                if (!input.value || !input.value.startsWith('+56 9 ')) {
                    input.value = formatearTelefonoChile(input.value || '');
                }
                input.addEventListener('keydown', function (e) {
                    const pos = input.selectionStart || 0;
                    const sel = (input.selectionEnd || 0) - pos;
                    if (e.key === 'Backspace' && pos <= 6 && sel === 0) {
                        e.preventDefault();
                        return;
                    }
                    if (e.key === 'Delete' && pos < 6) {
                        e.preventDefault();
                        return;
                    }
                    if (!esTeclaControlOAtajo(e) && !/^[0-9]$/.test(e.key)) {
                        e.preventDefault();
                    }
                });
                input.addEventListener('focus', function () {
                    if (!input.value.startsWith('+56 9 ')) {
                        input.value = formatearTelefonoChile(input.value);
                    }
                    if ((input.selectionStart || 0) < 6) {
                        const fin = input.value.length;
                        setTimeout(function () {
                            try {
                                input.setSelectionRange(fin, fin);
                            } catch (_) {}
                        }, 0);
                    }
                });
            } else if (tipo === 'entero-positivo') {
                input.addEventListener('keydown', function (e) {
                    if (esTeclaControlOAtajo(e)) return;
                    if (!/^[0-9]$/.test(e.key)) {
                        e.preventDefault();
                    }
                });
                input.addEventListener('focus', function () {
                    if (input.value === '0') {
                        input.select();
                    }
                });
            } else if (tipo === 'decimal-positivo') {
                input.addEventListener('keydown', function (e) {
                    if (esTeclaControlOAtajo(e)) return;
                    if (!/^[0-9.,]$/.test(e.key)) {
                        e.preventDefault();
                    }
                });
                input.addEventListener('focus', function () {
                    if (input.value === '0' || input.value === '0.00' || input.value === '0.0') {
                        input.select();
                    }
                });
            } else if (tipo === 'rut') {
                input.addEventListener('keydown', function (e) {
                    if (esTeclaControlOAtajo(e)) return;
                    if (!/^[0-9kK.-]$/.test(e.key)) {
                        e.preventDefault();
                    }
                });
            } else if (tipo === 'solo-letras') {
                input.addEventListener('keydown', function (e) {
                    if (esTeclaControlOAtajo(e)) return;
                    if (/^[0-9]$/.test(e.key)) {
                        e.preventDefault();
                    }
                });
            } else if (tipo === 'periodo') {
                input.addEventListener('keydown', function (e) {
                    if (esTeclaControlOAtajo(e)) return;
                    if (!/^[0-9-]$/.test(e.key)) {
                        e.preventDefault();
                    }
                });
            }

            input.addEventListener('input', function () {
                sanitizarValor(input);
            });

            input.addEventListener('paste', function () {
                setTimeout(function () {
                    sanitizarValor(input);
                }, 0);
            });
        });

        // Presupuesto: impedir elegir fecha_fin anterior a fecha_inicio en el calendario
        const fechaInicio = document.getElementById('id_fecha_inicio');
        const fechaFin = document.getElementById('id_fecha_fin');
        if (fechaInicio && fechaFin) {
            const sincronizarMinFecha = function () {
                if (fechaInicio.value) {
                    fechaFin.min = fechaInicio.value;
                    if (fechaFin.value && fechaFin.value < fechaInicio.value) {
                        fechaFin.value = fechaInicio.value;
                    }
                }
            };
            fechaInicio.addEventListener('change', sincronizarMinFecha);
            sincronizarMinFecha();
        }

        // Cuenta nueva: autocompletar saldo_actual con saldo_inicial mientras el usuario no lo modifique manualmente
        const saldoInicial = document.getElementById('id_saldo_inicial');
        const saldoActual = document.getElementById('id_saldo_actual');
        if (saldoInicial && saldoActual && (!saldoInicial.value || saldoInicial.value === '0')) {
            let saldoActualEditado = false;
            saldoActual.addEventListener('input', function () {
                saldoActualEditado = true;
            });
            saldoInicial.addEventListener('input', function () {
                if (!saldoActualEditado) {
                    saldoActual.value = saldoInicial.value;
                }
            });
        }
    });
})();
