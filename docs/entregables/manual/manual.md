# 1. Introducción

## 1.1 Propósito del manual

Este manual explica cómo usar el Sistema Integral de Gestión de Créditos, Cobranzas y Refinanciación (SIG-CCR). Describe, para cada perfil de usuario, las tareas que puede realizar, los pasos a seguir, los datos que se ingresan y los mensajes con que responde el sistema.

Corresponde a la versión 1.0.0 del sistema, con todas las funciones de las cuatro iteraciones de Construcción y las incorporadas durante la Transición: modelo de contrato configurable, declaración de persona expuesta políticamente, consulta de los datos del CUIL o CUIT, cambio de contraseña, derechos del titular de los datos, tema oscuro e impresión formal.

## 1.2 Destinatarios

| **Perfil**          | **Ámbito** | **Tareas principales**                                                                                                                                      |
|---------------------|------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Administrador       | Panel      | Usuarios internos y sus roles, auditoría, copias de seguridad y alertas técnicas.                                                                           |
| Gerente             | Panel      | Tablero y reportes, resolución de solicitudes y refinanciaciones, fondos, cajas, líneas de crédito, parámetros, campañas y régimen informativo.             |
| Analista de Crédito | Panel      | Clientes y legajos, pre-registros, simulaciones, solicitudes, verificación, contingencias, alternativas, contratos y propuestas de refinanciación.          |
| Cajero              | Panel      | Apertura y cierre de caja, cobros, comprobantes, pagos electrónicos, liquidaciones, cancelaciones anticipadas, saldos a favor, devoluciones y revocaciones. |
| Cliente             | Portal     | Pre-registro, estado de cuenta, pago de cuotas, comprobantes, solicitudes, ofertas, propuestas de refinanciación y datos personales.                        |

## 1.3 Convenciones

- Los botones y las opciones que se presionan figuran en **negrita**: por ejemplo, **Registrar cliente**.

- Las opciones del menú figuran en *cursiva*, con el recorrido separado por flechas: *Crédito → Clientes*.

- Los mensajes que muestra el sistema figuran entre comillas angulares: «Cliente registrado.».

- Los importes se expresan en pesos argentinos, con coma decimal. Las fechas, en el formato día/mes/año.

> **Importante:** Las pantallas de este manual se tomaron del entorno de pruebas, con datos ficticios. Los nombres, documentos e importes no corresponden a personas reales.

# 2. Primeros pasos

## 2.1 Requisitos

El SIG-CCR es una aplicación web: solo requiere un navegador actualizado (Chrome, Edge o Firefox) y conexión con el servidor de la entidad. Funciona en computadoras, tabletas y teléfonos; en pantallas angostas el menú se despliega con un botón y las tablas se desplazan dentro de su recuadro.

| **Ámbito**            | **Dirección**               | **Quién lo usa**                                                    |
|-----------------------|-----------------------------|---------------------------------------------------------------------|
| Panel administrativo  | https://\<servidor\>/admin  | Personal de la entidad (Administrador, Gerente, Analista y Cajero). |
| Portal de autogestión | https://\<servidor\>/portal | Clientes de la entidad y personas que se pre-registran.             |

Las sesiones del panel y del portal son independientes: haber iniciado una no abre la otra.

## 2.2 Ingresar al sistema

![Inicio de sesión del panel administrativo](01-login-panel)

1.  Abra la dirección del panel en el navegador.

2.  Ingrese su **correo electrónico** y su **contraseña**.

3.  Presione **Iniciar sesión**. Se abre la pantalla principal con el menú de su rol.

Si el correo o la contraseña no son correctos, el sistema responde «Usuario o contraseña incorrectos.» sin indicar cuál de los dos datos falló. A partir del tercer intento fallido avisa cuántos intentos quedan; al quinto, la cuenta se bloquea durante 15 minutos, aun con la contraseña correcta.

## 2.3 Primer ingreso y contraseña

Cuando el Administrador registra a un usuario, este recibe por correo un enlace para definir su contraseña, válido por 24 horas. La contraseña debe tener entre 15 y 128 caracteres y no puede ser una contraseña conocida por filtraciones públicas (las que figuran en listas de contraseñas filtradas, como las más usadas). Se recomienda usar una frase fácil de recordar.

## 2.4 Recuperar el acceso

![Recuperación del acceso](02-recuperar)

1.  En el inicio de sesión, presione **¿Olvidó su contraseña?**.

2.  Ingrese su correo y presione **Enviar instrucciones**. El sistema muestra el mismo mensaje exista o no la cuenta, para no revelar qué correos están registrados.

3.  Abra el enlace recibido (vence en 15 minutos), defina la contraseña nueva, repítala en la confirmación y presione **Guardar contraseña**.

Cada enlace sirve una sola vez. Si pide dos recuperaciones seguidas, solo vale el último enlace. Al definir la contraseña nueva se cierran las sesiones abiertas en otros dispositivos.

## 2.5 Pantalla principal y menú

![Pantalla principal del panel (perfil Gerente)](03-inicio-gerente)

El menú lateral agrupa las funciones en *Crédito*, *Caja y cobranzas*, *Cartera*, *Gestión* y *Administración*. Cada usuario ve solo las opciones que su rol permite; si abre una dirección sin permiso, el sistema muestra la pantalla de acceso denegado sin ningún dato. Al pie del menú figuran el nombre y el rol del usuario y la opción **Cerrar sesión**.
En la pantalla principal, **Trabajo pendiente** muestra las colas que su rol puede atender (por ejemplo, solicitudes por verificar o por resolver) con su cantidad, y avisa si todavía no abrió la caja de la jornada.

La opción *Alertas* muestra los avisos dirigidos a su rol (por ejemplo, una solicitud que requiere resolución o un correo que no pudo enviarse), con un contador de las no vistas. Cada alerta indica su causa y un enlace a la acción pendiente.

![Alertas del usuario](04-alertas)

![El panel en un teléfono: el menú se despliega con el botón superior](05-celular-menu)

## 2.6 Elementos comunes de las pantallas

- **Listados y búsquedas.** Cada listado tiene un solo buscador con los botones **Buscar** y **Limpiar**; en el celular los filtros se pliegan. Las tablas permiten ordenar por columna y se paginan: arriba y abajo de la tabla figuran el selector de registros por página («Mostrar [n] registros»), el detalle «Mostrando X a Y de Z registros» y los botones Primera, Anterior, las páginas vecinas, Siguiente y Última. En el celular se muestra solo la página actual. Las búsquedas por documento, CUIT o CUIL se envían sin dejar el dato en la dirección del navegador.

- **Formularios.** Los campos obligatorios están indicados. Si un dato no es válido, el mensaje aparece debajo del campo y no se registra nada hasta corregirlo. Todas las fechas se eligen con el selector de fechas del navegador y los filtros de los listados tienen los mismos botones.

- **Confirmaciones.** Las operaciones que no se pueden deshacer (cobros, anulaciones, cambios de estado) piden confirmación en una ventana del navegador. Si se cancela, no se realiza ninguna acción.

- **Motivos.** Las desactivaciones, anulaciones y rechazos exigen un motivo, que queda registrado en la auditoría.

- **Edición simultánea.** Si dos usuarios modifican el mismo registro, el segundo recibe «El registro … fue modificado por otra operación. Actualice la pantalla y vuelva a intentarlo.» y sus cambios no pisan los del primero.

- **Impresión.** Los comprobantes, constancias, contratos y reportes tienen un botón para imprimir o guardar en PDF. La versión impresa es formal: oculta el menú, repite en cada hoja el nombre de la entidad y el título, e incluye la fecha y hora de emisión, el usuario que la emitió y «Página N de M». La impresión sale siempre en tema claro.

![Informe impreso: entidad, título, fecha y hora de emisión y número de página](97-impresion-formal)

## 2.7 Cerrar la sesión e inactividad

Para salir, presione **Cerrar sesión** al pie del menú y confirme: el sistema vuelve al inicio con «La sesión se cerró correctamente.». Por seguridad, la sesión del panel finaliza sola después de 30 minutos sin actividad y la del portal, después de 15; al volver a operar, el sistema pide iniciar sesión con el aviso «La sesión finalizó por inactividad.».

## 2.8 Cambiar la contraseña

Cualquier usuario puede cambiar su contraseña cuando quiera. En el panel, presione **Cambiar contraseña** al pie del menú lateral; en el portal, abra *Mi perfil* y presione **Cambiar contraseña**.

![Cambio de la propia contraseña](99-cuenta-contrasena)

1.  Escriba la contraseña actual.

2.  Escriba la contraseña nueva y repítala en la confirmación. Rige la misma política que al definirla por primera vez: entre 15 y 128 caracteres y que no figure en las listas de contraseñas filtradas.

3.  Presione **Cambiar contraseña**. El sistema responde «La contraseña se cambió. Las demás sesiones abiertas con esta cuenta se cerraron.» (en el portal, «… con su cuenta …»).

Si la contraseña actual no es correcta, el sistema informa «La contraseña actual no es correcta.» y no cambia nada. El cambio queda registrado en la auditoría, sin la contraseña.

## 2.9 Tema oscuro

El sistema sigue la preferencia del sistema operativo: si la computadora o el teléfono usan el tema oscuro, las pantallas se muestran en tema oscuro. También se puede elegir con el botón **Tema oscuro** de la barra lateral del panel o de la barra del portal; la elección se recuerda en ese navegador. Los textos y los bordes de los campos conservan el contraste de lectura en los dos temas, y lo que se imprime sale siempre en tema claro.

![Tablero gerencial en tema oscuro](96-tema-oscuro)

# 3. Administrador

El Administrador gestiona las cuentas del personal, consulta la auditoría y es responsable de las copias de seguridad. También recibe las alertas técnicas, como los correos que no pudieron enviarse.

## 3.1 Registrar un usuario interno

![Administración → Usuarios](10-usuarios)

1.  Ingrese a *Administración → Usuarios* y presione **Registrar usuario**.

2.  Complete nombre, apellido, número de documento (sin puntos), correo electrónico y rol: Administrador, Gerente, Analista de Crédito o Cajero.

3.  Presione **Registrar usuario**. El usuario queda *Pendiente de activación* y recibe por correo el enlace para definir su contraseña (24 horas).

![Registro de un usuario interno](11-usuario-nuevo)

No se admite un correo o un documento ya registrado. El documento se ingresa solo con números; «28.999.111» se toma como 28999111.

## 3.2 Consultar y modificar usuarios

En *Administración → Usuarios* busque por nombre, documento, rol o estado y abra la ficha del usuario. Desde la ficha puede:

- **Modificar** sus datos. Si cambia el correo, el anterior sigue vigente hasta que el usuario abra el enlace enviado al nuevo (30 minutos).

- **Restablecer credenciales**: el usuario recibe un enlace para definir otra contraseña; sus sesiones abiertas finalizan al definirla.

- **Asignar rol**: el cambio rige en la siguiente acción del usuario, que debe volver a iniciar sesión y verá el menú del rol nuevo.

- **Desactivar** con motivo: el usuario no puede ingresar y sus sesiones se cierran. No es posible desactivarse a sí mismo ni desactivar al último Administrador.

- **Reactivar**: el usuario vuelve a ingresar con su contraseña.

![Ficha de un usuario interno](12-usuario-ficha)

## 3.3 Consultar la auditoría

Todas las operaciones quedan registradas con su fecha y hora, responsable, acción, objeto, resultado y datos. Las contraseñas y los códigos de los enlaces nunca se registran.

1.  Ingrese a *Administración → Auditoría*.

2.  Filtre por rango de fechas, responsable, tipo de operación (incluidas las *decisiones automáticas* de los procesos), objeto o resultado y presione **Buscar**. El listado se pagina: elija 10, 25, 50 o 100 registros por página (25 por defecto).

3.  Presione **Detalle** para ver los datos registrados y el rol o el proceso que realizó la operación.

![Registro de auditoría](13-auditoria)

El Gerente también puede consultar la auditoría. Si la fecha final es anterior a la inicial, el sistema lo indica junto al campo.

## 3.4 Copias de seguridad

El sistema genera automáticamente una copia de seguridad completa todos los días a las 02:00 y conserva las de los últimos 30 días. Cada copia incluye la base de datos y los documentos de los legajos, se verifica al generarse y se guarda cifrada con un código de verificación (SHA-256). Si una copia automática falla, el Administrador recibe una alerta.

![Administración → Copias de seguridad](15-copias)

### Generar una copia manual

1.  Ingrese a *Administración → Copias de seguridad*. La pantalla muestra el destino de las copias y su espacio libre.

2.  Escriba una **descripción** (por ejemplo, «Antes del cierre de mes») y presione **Generar copia**; confirme el aviso.

3.  La copia queda *Solicitada* y se genera en el minuto siguiente; la pantalla se actualiza sola hasta mostrar «Copia N generada y verificada.».

Mientras una copia está en curso, el botón queda deshabilitado con el aviso «Hay una copia en curso…».

### Descargar una copia

1.  Abra una copia *Verificada* y presione **Descargar copia**; confirme el aviso.

2.  Para comprobar que el archivo llegó íntegro, calcule su código en la computadora (en Windows: certutil -hashfile \<archivo\> SHA256) y compárelo con el que muestra la pantalla.

![Detalle de una copia verificada](16-copia-ver)

Antes de entregar el archivo, el sistema recalcula su código. Si no coincide, informa «La copia está corrupta…», la marca *Corrupta* y no permite descargarla ni restaurarla.

### Restaurar una copia

> **Importante:** La restauración reemplaza toda la información actual por la de la copia: se pierden las operaciones registradas después de la fecha de la copia y se cierran todas las sesiones. Úsela solo ante una pérdida o daño de los datos.

1.  Abra la copia y presione **Restaurar esta copia**. Lea la advertencia.

2.  Escriba la palabra **RESTAURAR** en el campo de confirmación y presione **Restaurar la copia**.

3.  El sistema entra en modo mantenimiento: el panel y el portal muestran *Sistema en mantenimiento* con la etapa en curso (copia del estado actual, cierre de sesiones, restauración y verificación).

4.  Al terminar, la pantalla muestra «Restauración finalizada». Vuelva a iniciar sesión.

![Confirmación de la restauración](17-copia-restaurar)

Antes de restaurar, el sistema guarda una copia del estado actual (*Previa a una restauración*). En *Copias de seguridad*, el aviso de la última restauración informa el resultado y las operaciones posteriores a la copia que deben volver a registrarse. Si la restauración falla, el sistema intenta volver al estado anterior y sale del modo mantenimiento.

# 4. Analista de Crédito

El Analista atiende a los clientes: registra sus datos y legajo, simula y registra solicitudes, verifica la documentación, completa las evaluaciones de contingencia, confirma la alternativa elegida por el cliente e incorpora el contrato firmado. También prepara las propuestas de refinanciación.

## 4.1 Registrar un cliente

![Crédito → Clientes](20-clientes)

1.  Ingrese a *Crédito → Clientes* y presione **Registrar cliente**.

2.  Elija el tipo: **Persona humana** o **Persona jurídica**.

3.  Ingrese el CUIL o CUIT, que figura primero en el formulario, y presione **Consultar los datos del CUIT/CUIL**. Al ingresar un CUIL válido el sistema consulta la Central de Deudores del BCRA y completa el DNI, el nombre y el apellido (o la razón social, si es un CUIT) para que usted los confirme o corrija; no completa el domicilio ni otros datos. Si la persona no figura o el servicio no responde, el sistema informa «No es posible obtener los datos de esta persona.» y usted completa los datos manualmente.

![Consulta de los datos del CUIL al registrar un cliente](94-cliente-padron)

4.  Complete la identificación: nombre y apellido (o razón social), documento, fecha de nacimiento, estado civil, nacionalidad, ocupación o actividad principal, domicilio (provincia, localidad, código postal y calle), correo y teléfono.

5.  Complete los datos económicos: categoría de ingresos (relación de dependencia, jubilado o pensionado, monotributista con su categoría, empresa) e ingresos mensuales declarados.

6.  Registre si el cliente es **persona expuesta políticamente** (Sí o No) y la aceptación de la política de tratamiento de datos, con la leyenda de la Agencia de Acceso a la Información Pública que figura en el formulario, y, si corresponde, de las comunicaciones comerciales. La declaración jurada firmada por el cliente se adjunta en su propia sección, junto a la respuesta.

7.  Adjunte los documentos que pide la categoría (por ejemplo, documento de identidad y recibos de sueldo), en PDF o imagen de hasta 5 MB cada uno. La declaración jurada de persona expuesta políticamente puede adjuntarse ahora o más adelante desde el perfil: no impide el alta, pero sin ella el Cajero no puede liquidar un crédito.

![Declaración de persona expuesta políticamente en el alta del cliente](95-cliente-pep)

8.  Presione **Registrar cliente**. El sistema responde «Cliente registrado.» y abre el perfil.

![Registro de un cliente persona humana](21-cliente-nuevo)

El sistema controla que el CUIL corresponda al documento y su dígito verificador, que el cliente sea mayor de edad, que el correo y el documento no estén registrados y, para los monotributistas, que doce meses de ingresos no superen el tope de su categoría. Si el cliente se declara persona expuesta políticamente, el Gerente recibe una alerta. El documento admite de 6 a 8 dígitos, sin puntos.

Al registrarlo, se crea la cuenta del portal del cliente, *Pendiente de activación*, y se le envía un correo para verificar su dirección y definir su contraseña.

## 4.2 Perfil, legajo y modificaciones

![Perfil del cliente con su legajo](22-cliente-ficha)

- **Legajo.** Desde el perfil se agregan documentos y se descargan con su nombre original.

- **Modificar datos.** Cambia domicilio, ingresos u otros datos; la auditoría guarda los valores anteriores y nuevos.

- **Cambiar el correo.** Requiere registrar la evidencia de identidad; el correo anterior sigue vigente hasta que el cliente verifica el nuevo.

- **Comunicaciones comerciales.** Se otorgan o revocan con la fecha y el medio.

- **Historial.** Muestra los antecedentes crediticios del cliente en la entidad.

- **Desactivar y reactivar** con motivo. Un cliente desactivado no puede usar el portal ni registrar solicitudes; al reactivarlo debe volver a activar su acceso al portal.

## 4.3 Pre-registros del portal

Las personas que todavía no son clientes pueden pre-registrarse en el portal. Cuando verifican su correo, el Analista recibe una alerta y el pre-registro aparece en *Crédito → Pre-registros del portal*.

1.  Abra el pre-registro desde la bandeja o desde la alerta (**Ver el pre-registro**).

2.  Cuando la persona se presente en la sucursal con su documento, presione **Completar el alta**: se abre el registro de cliente con los datos del pre-registro ya cargados.

3.  Complete el resto de los datos y la documentación y presione **Registrar cliente**. El pre-registro queda *Completado*.

4.  Si la persona no se presenta, presione **Descartar** con un motivo de al menos 5 caracteres.

![Detalle de un pre-registro](25-pre-registro)

## 4.4 Simular un crédito

1.  Ingrese a *Crédito → Simulador* (o presione **Simular** en el perfil del cliente).

2.  Elija el cliente, la **línea de crédito**, el **importe** y la **cantidad de cuotas**, dentro de los límites de la línea.

3.  Presione **Simular**. El sistema responde «Simulación registrada. Es preliminar: no genera solicitud ni deuda y vale por 7 días corridos.».

![Resultado de una simulación con el plan de cuotas](27-simulacion)

La simulación muestra los datos del cliente y su capacidad de pago, la cuota, la TEA, el costo financiero total (CFTEA), el total a pagar y el plan de cuotas por el sistema francés: la cuota pura es constante, el interés baja y el capital sube en cada cuota. A la cuota se suman el gasto administrativo y el IVA sobre el interés y el gasto. El plan se pagina de a 12 cuotas y se puede imprimir completo.

Con *Crédito → Comparar líneas* se comparan todas las líneas que admiten al cliente según el criterio elegido (mayor monto prestable o menor costo): cada línea viable muestra su monto máximo y su CFTEA, y las no viables, su motivo.

## 4.5 Registrar la solicitud

1.  Desde la simulación vigente, presione **Registrar solicitud**.

2.  Revise los datos y confirme con **Registrar solicitud**. El sistema responde «Solicitud N.º … registrada: queda pendiente de verificación del legajo. No implica otorgamiento ni desembolso.».

Un cliente no puede tener dos solicitudes en trámite en la misma línea. Si la simulación venció, el sistema pide generar una nueva. Una simulación cuya cuota supera la capacidad de pago del cliente se muestra como referencia, con el importe máximo que puede financiar, pero no se puede formalizar como solicitud. Si al cliente le falta algún dato de identificación (nacionalidad, ocupación o la declaración de persona expuesta), el sistema pide completarlo antes.

## 4.6 Verificar el legajo

1.  Abra la solicitud desde *Crédito → Solicitudes* y presione **Verificar legajo**.

2.  Para cada documento elija **Conforme**, **Observado** (con el motivo) o **Faltante**.

3.  Elija el resultado: **Verificada**, **Observada** (con observaciones de al menos 10 caracteres) o **Rechazada** (con el motivo documental).

4.  Presione **Registrar revisión**.

![Verificación del legajo de una solicitud](33-verificar)

Con el legajo verificado, la solicitud pasa a *Pendiente de evaluación* y la evaluación crediticia automática la procesa en pocos minutos. Si queda *Observada*, la solicitud pasa a *Pendiente de documentación*: cuando el cliente presenta lo pedido, use **Registrar corrección** para adjuntarlo o registrar una aclaración; la solicitud vuelve a *Pendiente de verificación*.

## 4.7 Evaluación crediticia

La evaluación es automática: consulta la Central de Deudores del BCRA, calcula el puntaje con los indicadores y pesos que define el Gerente y clasifica la solicitud en una categoría. El resultado puede ser:

| **Resultado**               | **Qué sucede**                                                                                                              |
|-----------------------------|-----------------------------------------------------------------------------------------------------------------------------|
| Favorable                   | Se generan las alternativas de financiación y la solicitud pasa a *Pendiente de selección de plan*.                         |
| Requiere análisis gerencial | La solicitud pasa a *Pendiente de resolución* y el Gerente recibe una alerta.                                               |
| Desfavorable                | La solicitud queda *Rechazada*. Una situación 5 vigente en la Central de Deudores es excluyente, cualquiera sea el puntaje. |

Presione **Ver detalle de la evaluación** para ver el puntaje, la categoría, cada indicador con su peso y aporte, el resumen de la Central de Deudores y la vigencia de la evaluación.

![Detalle de la evaluación crediticia](32-evaluacion)

### Evaluación de contingencia

Si la Central de Deudores no responde, la solicitud pasa a *Pendiente de evaluación de contingencia* y aparece en *Crédito → Contingencias*. El Analista consulta los antecedentes por otro medio y los registra:

1.  Abra la solicitud desde *Crédito → Contingencias*.

2.  Registre los antecedentes consultados, las deudas informadas (entidad, período mm/aaaa de los últimos 12 meses, situación de 1 a 6 y monto), la recomendación (Favorable o Desfavorable) y una justificación.

3.  Presione **Registrar evaluación de contingencia**. La solicitud queda pendiente de resolución: la recomendación no aprueba la solicitud; resuelve el Gerente.

## 4.8 Alternativas y confirmación

1.  En la solicitud *Pendiente de selección de plan*, presione **Alternativas**. Arriba figuran la capacidad de pago y el monto máximo financiable; primero aparece la combinación pedida y luego las demás.

2.  Presione **Ver y confirmar** en la alternativa que eligió el cliente: se muestran el plan completo, el gasto de otorgamiento, el neto a desembolsar, la TEA, el CFTEA y el vencimiento de la alternativa.

3.  Ingrese la **fecha de la conformidad** del cliente y el **medio** (por ejemplo, presencial con firma) y presione **Confirmar alternativa**.

Si la evaluación es favorable, el plan está dentro de la capacidad de pago y hay fondos disponibles, la solicitud se aprueba automáticamente: «Alternativa confirmada y solicitud aprobada automáticamente. La aprobación vence el …». La aprobación vence a las 72 horas hábiles; antes de esa fecha el crédito debe liquidarse. Si no hay fondos suficientes, la solicitud pasa a resolución del Gerente.

## 4.9 Contrato de préstamo

1.  Ingrese a *Crédito → Contratos* y abra la solicitud aprobada.

2.  Presione **Imprimir** para obtener el contrato, con el costo financiero total destacado, en dos ejemplares para la firma.

3.  Con el contrato firmado, adjunte la **constancia firmada** escaneada con su **fecha de recepción** y registre. El sistema responde «Constancia firmada incorporada al legajo: la solicitud ya puede liquidarse.».

![Contrato de préstamo de una solicitud aprobada](37-contrato)

> **Importante:** Sin la constancia firmada en el legajo, el Cajero no puede liquidar el crédito.

## 4.10 Consultar y cancelar solicitudes

En *Crédito → Solicitudes* se busca por número, documento o CUIT/CUIL, estado, línea y rango de fechas. La ficha de la solicitud muestra sus datos, el historial de estados con usuario y hora, la evaluación, las alternativas, las afectaciones de fondos, las alertas y la liquidación. Las secciones que todavía no existen figuran como «No registrada».

![Ficha de una solicitud liquidada](31-solicitud)

Para cancelar una solicitud en trámite, presione **Cancelar la solicitud** con el motivo; si estaba aprobada, el sistema pide una confirmación adicional y libera la reserva de fondos. Una solicitud liquidada no se puede cancelar.

## 4.11 Refinanciaciones

1.  Ingrese a *Cartera → Simular refinanciación* y busque al cliente. Solo se admiten créditos en mora; los activos figuran como no admitidos.

2.  Elija los créditos, la **TNA** y la **cantidad de cuotas** dentro de los límites de los parámetros de morosidad y presione **Simular**. La simulación separa el capital refinanciado del concepto no capitalizable (punitorios y su IVA) y no modifica la deuda.

3.  Presione **Registrar como propuesta**. La propuesta queda pendiente de resolución gerencial, vigente por 7 días corridos, y el Gerente recibe una alerta.

4.  Si el Gerente la observa, simule otra vez y registre una nueva versión de la misma propuesta.

5.  Aprobada la propuesta y aceptada por el cliente, presione **Registrar la aceptación y aplicar** con la fecha y el medio de la aceptación. El crédito nuevo reemplaza a los refinanciados, sin desembolso.

![Simulación de una refinanciación](41-refinanciacion-simular)

Si el cliente desiste, use **Cancelar la propuesta** con la fecha y el medio del desistimiento. Un pago o una condonación sobre los créditos incluidos deja la propuesta *Observada*, porque cambia la deuda.

## 4.12 Consultas de líneas y campañas

El Analista consulta las líneas de crédito vigentes (*Crédito → Líneas de crédito*) con sus condiciones, y las campañas crediticias con sus ofertas (*Cartera → Campañas*), pero no las modifica.

## 4.13 Derechos del titular de los datos

Los clientes pueden pedir el acceso, la rectificación, la actualización o la supresión de sus datos personales, o que una persona revise una decisión automatizada (Ley 25.326). El pedido llega desde el portal (7.7) o lo registra el Analista cuando el cliente se presenta en la sucursal. Lo atienden el Analista y el Gerente desde *Crédito → Derechos del titular*.

![Solicitudes de derechos del titular](120-derechos-panel)

1.  En el listado filtre por estado y por tipo de pedido. Cada solicitud muestra su **fecha límite** con su situación: en plazo, por vencer o vencida. Mientras no se responde, el sistema mantiene una alerta.

2.  Para registrar un pedido hecho en la sucursal, verifique la identidad con el documento original y presione **Registrar solicitud de derechos** en el perfil del cliente. Elija el pedido, escriba el detalle (de 10 a 1.000 caracteres) y presione **Registrar solicitud**. Si pide la revisión de una decisión automatizada, elija la solicitud de crédito rechazada.

![Registro de una solicitud de derechos en la sucursal](121-derecho-nuevo)


3.  Abra la solicitud, escriba la respuesta (de 10 a 1.000 caracteres), elija **Atendida** o **Denegada** (cuando la ley o una obligación legal lo impide) y presione **Registrar respuesta**. La respuesta queda a disposición del cliente en el portal.

![Detalle de una solicitud de derechos y su respuesta](122-derecho-ver)


Los plazos son de 10 días corridos para el acceso y para la revisión de una decisión automatizada, y de 5 días hábiles (según el calendario operativo) para la rectificación, la actualización y la supresión. No se admite un pedido repetido mientras haya otro pendiente del mismo tipo. La revisión de una decisión automatizada la resuelve solo quien puede resolver solicitudes de crédito, es decir, el Gerente.

# 5. Gerente

El Gerente supervisa la operación: consulta el tablero y los reportes, resuelve las solicitudes y propuestas que requieren su decisión, administra los fondos, las cajas, las líneas de crédito y los parámetros del negocio, y genera el régimen informativo de deudores.

## 5.1 Tablero gerencial

![Gestión → Tablero gerencial](50-tablero)

Arriba se destacan cuatro indicadores clave: índice de morosidad, saldo deudor total, cobros confirmados y disponible para nuevas colocaciones. Debajo, el tablero reúne los indicadores del período en ocho grupos: flujo de caja, cartera, morosidad, cobranzas y recupero, solicitudes, refinanciaciones, campañas y proyección de fondos. El período se elige como día, semana, mes o rango de fechas. Cada grupo tiene el enlace **Ver el reporte** con el detalle.

## 5.2 Reportes de gestión

1.  Ingrese a *Gestión → Reportes* y elija el reporte.

2.  Elija el período, con el selector de fechas, y los criterios propios del reporte (por ejemplo, línea, estado, cliente, caja, Cajero, medio de pago o antigüedad de la mora) y presione **Generar reporte**. Si la fecha final es anterior a la inicial, el sistema lo indica junto al campo. El filtro de cliente busca por nombre o razón social.

![Filtros de un reporte con el selector de fechas](98-filtros-fechas)

3.  Use **Imprimir o PDF** para la versión impresa o **Exportar a Excel** para descargar el archivo .xlsx.

| **Reporte**                 | **Contenido**                                                                                                           |
|-----------------------------|-------------------------------------------------------------------------------------------------------------------------|
| Cartera crediticia          | Créditos otorgados y activos, saldo deudor por concepto, capital vencido e índice de morosidad, por estado y por línea. |
| Morosidad                   | Cuotas vencidas, clientes con atraso, punitorios, deuda vencida por tramos de 1-30, 31-60, 61-90 y más de 90 días.      |
| Cobranzas y recupero        | Total cobrado por medio, recupero de mora, efectividad de cobranza, anulaciones y saldos a favor.                       |
| Solicitudes y otorgamientos | Solicitudes por resultado, importes, tiempos promedio y tasas de aprobación y rechazo.                                  |
| Refinanciaciones            | Propuestas por estado, deuda refinanciada, punitorios condonados e impacto sobre la cartera.                            |
| Proyección de fondos        | Disponibilidad actual y proyectada con ingresos y egresos esperados y compromisos.                                      |
| Campañas                    | Ofertas emitidas, aceptadas, rechazadas y vencidas y capital asignado, comprometido y colocado.                         |

![Reporte de cartera crediticia](52-reporte-cartera)

## 5.3 Resolver solicitudes

1.  Ingrese a *Crédito → Resolver solicitudes*. Cada solicitud muestra la evaluación, la capacidad de pago actual y los fondos disponibles; los documentos del legajo se abren con **Ver**.

2.  Presione **Resolver** y elija la decisión: **Aprobar** (una alternativa existente o un plan definido por usted con importe y cuotas), **Rechazar** o **Devolver** a una etapa anterior para que el Analista la retome.

3.  Escriba el fundamento y presione **Registrar la resolución**.

Al aprobar se reservan los fondos del neto a desembolsar; si no alcanzan, el sistema lo informa y no aprueba. Si el plan lo definió el Gerente, el Cajero debe registrar la conformidad del cliente antes de liquidar.

## 5.4 Fondos

![Gestión → Fondos](56-fondos)

La pantalla muestra el disponible libre, las reservas y compromisos y la última proyección. Para registrar un movimiento:

1.  Elija el tipo (por ejemplo, aporte de capital o gasto), si es **Ingreso** o **Egreso**, y si es **Programado** (fecha futura) o realizado.

2.  Ingrese el importe, la fecha y el concepto, y presione **Registrar movimiento**: «Movimiento registrado. La disponibilidad se actualizó.».

Un egreso no puede superar el disponible libre. Un movimiento programado se confirma cuando llega su fecha. Un movimiento cargado por error se corrige con **Registrar el movimiento inverso**, con motivo.

## 5.5 Cajas

- **Registrar una caja** en *Caja y cobranzas → Cajas* con su código (por ejemplo, CAJA-01), nombre y ubicación.

- **Asignar** la caja a un Cajero desde una fecha; una caja tiene una sola asignación vigente.

- **Inhabilitar** o **rehabilitar** una caja con motivo. No se puede inhabilitar una caja con la jornada abierta.

- **Movimientos de caja** e **Informe de caja diaria** muestran las jornadas, los cobros por medio de pago y las conciliaciones de cierre de todos los Cajeros.

![Informe de caja diaria](74-caja-diaria)

![Cajas con su asignación](65-cajas)

## 5.6 Anular cobros y autorizar devoluciones

1.  En *Caja y cobranzas → Anular cobros* busque el cobro y presione **Anular el cobro** con el motivo. Si hay cobros posteriores sobre las mismas cuotas, el sistema pide confirmarlos.

2.  La anulación devuelve el saldo a las cuotas y deja el importe como saldo a favor del cliente. Los cobros de una cancelación anticipada o de una revocación no se anulan.

![Anulación de cobros](67-anular)

Las devoluciones de saldos a favor se autorizan en *Caja y cobranzas → Autorizar devoluciones*: elija el saldo, el medio (transferencia a un CBU del titular o el medio de pago original, si provino de un pago electrónico) y presione **Autorizar la devolución**. El importe queda reservado y el Cajero recibe la alerta para ejecutarla. No se admiten CVU ni cuentas de terceros.

## 5.7 Líneas de crédito

1.  Ingrese a *Crédito → Líneas de crédito* y presione **Registrar línea**.

2.  Complete identificación, descripción, tipo de persona admitida, categorías de ingresos, importes mínimo y máximo, cuotas mínimas y máximas, TNA, gasto de otorgamiento, gasto administrativo (importe fijo o porcentaje del capital por cuota), edades admitidas y la documentación exigida por categoría.

3.  Indique la fecha desde la que rige y presione **Registrar línea**: «Línea registrada con su versión 1 de condiciones…».

![Registro de una línea de crédito](64-linea-nueva)

Cada modificación crea una nueva versión de las condiciones desde la fecha indicada, que no puede ser pasada. Las solicitudes en trámite conservan la versión con que se registraron; si las hay, el sistema pide confirmar el cambio. Una línea se puede **Suspender** y **Reactivar** con motivo.

## 5.8 Parámetros del negocio

Los parámetros se registran por versiones con fecha de vigencia y motivo; el historial conserva las anteriores. No se admite una fecha de vigencia pasada.

| **Parámetros** | **Qué definen**                                                                                                                                     |
|----------------|-----------------------------------------------------------------------------------------------------------------------------------------------------|
| Evaluación     | Indicadores y pesos del puntaje, categorías y resultado de cada una.                                                                                |
| Estructuración | Porcentaje de afectación de ingresos, IVA, vigencia de las alternativas, redondeo, escalones de importe y tope global por cliente.                  |
| Morosidad      | Tasa punitoria diaria y su tope sobre la TNA, días de tolerancia, umbral de mora avanzada, límite de condonación y condiciones de refinanciación.   |
| Campañas       | Umbral de disponibilidad para activar campañas, línea habilitada, capital máximo, elegibilidad de clientes, comunicación y vigencia de las ofertas. |

![Parámetros de morosidad](59-parametros-morosidad)

También en *Gestión*: el **Calendario operativo** (feriados y cierres de la entidad, de a uno o con carga anual), la **Documentación exigible** (tipos de documento y documentación sugerida por categoría) y las **Categorías del monotributo** (escala de topes anuales con su vigencia).

## 5.9 Refinanciaciones y condonación

1.  Abra la propuesta desde la alerta o desde *Cartera → Refinanciaciones* y presione **Resolver**.

2.  Elija **Aprobar**, **Observar** (el Analista registra una nueva versión) o **Rechazar**, escriba el fundamento y registre.

![Propuestas de refinanciación](40-refinanciaciones)

En *Cartera → Condonar punitorios* el Gerente puede condonar, con fundamento, hasta el porcentaje de los punitorios pendientes que fijan los parámetros de morosidad. La condonación reduce los punitorios y su IVA desde la cuota más antigua; nunca reduce el capital.

## 5.10 Campañas crediticias

Cuando la proyección diaria de fondos supera el umbral configurado, el sistema activa una campaña: selecciona a los clientes elegibles, calcula una oferta según la capacidad de pago de cada uno, les envía la oferta por correo y avisa al Gerente. Solo puede haber una campaña activa. La campaña se cierra por vencimiento de su vigencia, por alcanzar el capital asignado o por disponibilidad insuficiente.

![Detalle de una campaña con sus ofertas](71-campana)

## 5.11 Régimen informativo de deudores

Desde el primer día hábil de cada mes, el sistema genera el régimen informativo del mes anterior: clasifica a los deudores por situación según los días de atraso, genera el archivo con su código de verificación y avisa al Gerente.

1.  Ingrese a *Cartera → Régimen informativo* y abra el período: se ven los deudores por situación y el detalle por cliente.

2.  Presione **Descargar archivo** para presentarlo.

3.  Para rectificar un período cerrado, elija el mes, escriba el motivo y presione **Generar o rectificar**: se registra una nueva versión y la anterior queda *Rectificado*.

![Régimen informativo de un período](73-regimen-ver)

## 5.12 Modelo de contrato

El contrato de préstamo que se imprime para la firma (4.9) se arma con un modelo de cláusulas que el Gerente mantiene en *Gestión → Modelo de contrato*. Permite agregar o quitar cláusulas cuando cambian las normas o las políticas de la entidad, sin modificar el sistema.

![Modelo de contrato con sus cláusulas](93-modelo-contrato)

1.  Abra *Gestión → Modelo de contrato*. Se muestra el modelo vigente; si todavía no se registró ninguno, presione **Cargar el modelo inicial** y use el texto con que se construyó el contrato como punto de partida.

2.  Edite las cláusulas. Cada una tiene su forma (numerada, sin número o en recuadro), su título y su texto; con los botones de cada cláusula puede subirla, bajarla o quitarla, y con **Agregar cláusula** suma una nueva. Las cláusulas numeradas se numeran solas; las partes, el lugar y la fecha y las firmas se agregan al imprimir.

3.  En el texto, las variables se escriben entre llaves y el contrato las reemplaza con los datos del préstamo (por ejemplo, {importe}, {cftea} o {cuotas}; la pantalla lista todas). Los bloques {cuadro_cft} (costo financiero destacado) y {plan_cuotas} (plan de pago) van una sola vez, cada uno en un párrafo propio. Una línea en blanco separa párrafos y **texto** entre dobles asteriscos se imprime en negrita.

4.  Indique desde qué fecha rige (no puede ser pasada), escriba el motivo del cambio y presione **Registrar nueva versión**.

No se registra un modelo sin el costo financiero destacado ni el plan de pago, ni sin la cláusula de revocación con su plazo, ni con variables desconocidas o llaves sin cerrar: el sistema lo informa junto al campo. El nuevo modelo se aplica a los contratos que se generen desde la fecha indicada; los ya generados, firmados o no, conservan el texto con que se emitieron. Al pie de la pantalla figuran las versiones anteriores con su responsable y su motivo.

# 6. Cajero

El Cajero opera la caja asignada: la abre al comenzar la jornada, registra los cobros y desembolsos y la cierra con la conciliación de lo acreditado. La entidad no opera con efectivo: los cobros se reciben por transferencia, depósito o tarjeta, y los desembolsos se realizan por transferencia a un CBU del titular.

## 6.1 Abrir la caja

1.  Ingrese a *Caja y cobranzas → Mi caja*.

2.  Presione **Abrir caja**. El sistema responde «Caja abierta: ya puede registrar cobros por transferencia, depósito o tarjeta.».

![Caja y cobranzas → Mi caja](80-mi-caja)

Si no tiene una caja asignada, solicite la asignación al Gerente. La jornada sigue abierta aunque cierre el navegador; no puede tener dos cajas abiertas.
En *Mi caja*, **Registrar cobro** es la acción principal y **Cerrar caja**, la secundaria.

## 6.2 Cobro en ventanilla

1.  Ingrese a *Caja y cobranzas → Cobro en ventanilla* y busque al cliente.

2.  El sistema lista sus créditos con las cuotas pendientes en orden, con capital, interés, gastos, IVA, punitorios calculados hasta hoy y total.

3.  Marque las cuotas a cobrar, siempre desde la más antigua.

4.  Elija el **medio de pago** (transferencia o depósito, tarjeta de débito o de crédito), el **importe** y el **número de operación**. Puede combinar varios medios.

5.  Presione **Registrar el cobro** y confirme. El sistema responde «Cobro N.º … registrado por \$ …: 1 cuota(s) pagada(s).» y abre el comprobante.

![Cobro en ventanilla con cuotas vencidas y punitorios](81-cobro)

El cobro se imputa en este orden: punitorios, interés, gastos, IVA y capital. Si el importe es menor que el total, la cuota queda con saldo pendiente. Si la cuota integra una orden de pago electrónico pendiente, se muestra un aviso.

## 6.3 Comprobantes

En *Caja y cobranzas → Comprobantes de pago* se buscan los cobros por número, cliente o fecha. Desde el comprobante se puede reemitir e imprimir; la reemisión queda registrada y no genera un cobro nuevo.

![Comprobante de pago](83-comprobante)

## 6.4 Pagos electrónicos

1.  Ingrese a *Caja y cobranzas → Pagos electrónicos* y presione **Nueva orden**.

2.  Elija al cliente y las cuotas y presione **Generar la orden**. La orden muestra el enlace y el código QR de pago y vence a las 00:00.

3.  Entregue el enlace al cliente. Cuando la pasarela confirma el pago, la orden pasa a *Confirmada*, se registra el cobro y la cuota queda pagada.

En la consulta de órdenes se ven sus cuotas, transacciones, incidencias y cobro; **Consultar a la pasarela** actualiza su estado. Las diferencias de importe, los pagos de cuotas ya canceladas y los pagos en proceso generan incidencias que el sistema concilia automáticamente.

![Órdenes de pago electrónico](84-pagos-electronicos)

## 6.5 Liquidar créditos

1.  Ingrese a *Caja y cobranzas → Liquidar créditos*: figuran las solicitudes aprobadas con su vencimiento.

2.  Presione **Liquidar** y complete el documento verificado del cliente, el **CBU** del titular, el CUIT/CUIL del titular de la cuenta, la evidencia de titularidad, el número de la transferencia, la fecha y el importe (igual al neto a desembolsar).

3.  Presione **Registrar el desembolso**. El sistema responde «Crédito liquidado: se desembolsaron \$ …» y muestra la constancia de desembolso y el plan definitivo.

![Solicitudes aprobadas pendientes de liquidación](86-liquidaciones)

No se aceptan CVU de billeteras virtuales. Si falta la constancia firmada del contrato o la aprobación venció, el sistema no permite liquidar e indica el motivo.

## 6.6 Cancelación anticipada

1.  En *Caja y cobranzas → Cancelación anticipada*, busque al cliente y presione **Calcular** en el crédito.

2.  El detalle muestra las cuotas vencidas actualizadas, el capital de las no vencidas, el interés de la cuota en curso por los días transcurridos con su IVA, el total y la reducción de los intereses no devengados. No se cobra comisión.

3.  Registre el cobro por el total exacto con su medio y presione **Registrar la cancelación**. Todas las cuotas quedan pagadas y el crédito, *Cancelado*.

![Cálculo de la cancelación anticipada](87-cancelacion)

## 6.7 Saldos a favor y devoluciones

- **Aplicar saldo a favor**: busque al cliente, elija las cuotas, registre la conformidad (fecha y medio) y presione **Aplicar el saldo**.

- **Devoluciones**: ejecute las devoluciones que autorizó el Gerente con **Ejecutar la devolución**. Por transferencia, registre el comprobante; por el medio original, la pasarela confirma el reintegro.

## 6.8 Revocación del préstamo

El cliente puede revocar el préstamo dentro de los 10 días hábiles desde la recepción del contrato o el desembolso. En *Caja y cobranzas → Revocación del préstamo*:

1.  Abra el crédito: se muestra el importe a restituir (neto desembolsado más el interés por los días transcurridos y su IVA, menos lo pagado).

2.  Registre la comunicación del cliente con su fecha y medio y presione **Registrar la revocación**.

3.  Cuando el cliente transfiere el importe, presione **Confirmar la restitución** con el número de operación. El crédito queda *Revocado*.

## 6.9 Cerrar la caja

1.  Ingrese a *Mi caja → Cerrar caja*.

2.  Para cada medio de pago, ingrese el total efectivamente acreditado según el banco o el procesador de tarjetas.

3.  Si hay diferencias con lo registrado, explique la causa (al menos 10 caracteres).

4.  Presione **Cerrar la caja**. El sistema registra la conciliación; la sesión del Cajero sigue activa.

# 7. Portal del cliente

El portal de autogestión permite a los clientes consultar sus operaciones y pagar sus cuotas sin acercarse a la sucursal. Se ingresa desde la dirección del portal con el correo y la contraseña del cliente.

![Inicio de sesión del portal](100-portal-login)

## 7.1 Pre-registro para nuevos clientes

1.  En el inicio del portal, presione **¿Todavía no es cliente? Pre-registrarse**.

2.  Complete nombre, apellido, documento, CUIL, correo y, si lo desea, teléfono. Acepte la política de tratamiento de datos personales y presione **Pre-registrarme**.

3.  Abra el correo recibido (vence en 30 minutos) y presione **Verificar mi correo**.

4.  Acérquese a la sucursal con su documento para completar el alta.

![Formulario de pre-registro](102-pre-registro)

Si la persona ya es cliente, el sistema le indica que active su acceso con **Activar mi acceso**.

## 7.2 Activar el acceso

1.  Al registrarse como cliente recibe un correo para verificar su dirección y definir su contraseña. Si no lo recibió o venció, presione **Activar o rehabilitar acceso** en el inicio del portal.

2.  Elija el tipo de documento, ingrese el número y su correo registrado y presione **Activar mi acceso**.

3.  Abra el enlace recibido, defina su contraseña (15 a 128 caracteres) y presione **Guardar contraseña**.

![Activar o rehabilitar el acceso al portal](101-portal-activar)

![Inicio del portal con sus funciones](103-portal-inicio)

## 7.3 Estado de cuenta

Al ingresar, el inicio del portal resume «Su cuenta hoy»: el próximo vencimiento, el saldo deudor, las cuotas vencidas y el acceso directo a **Pagar cuotas**. El estado de cuenta muestra el saldo deudor total con su discriminación (capital, interés, gastos, IVA y punitorios), las cuotas vencidas con sus días de atraso, los próximos vencimientos, el saldo a favor y los créditos. Al abrir un crédito se ve el plan completo y el importe para cancelarlo hoy; al abrir una cuota, el detalle por concepto y si corresponden intereses punitorios.

![Estado de cuenta del cliente](104-estado-cuenta)

![Plan de cuotas de un crédito con el importe para cancelarlo hoy](105-plan-credito)

> **Importante:** Durante los días de tolerancia posteriores al vencimiento no se exigen intereses punitorios. Superada la tolerancia, se calculan desde el primer día de atraso.

## 7.4 Pagar una cuota

1.  Presione **Pagar una cuota** y marque las cuotas, empezando por la más antigua. El total a pagar incluye los punitorios a hoy.

2.  Presione **Generar la orden de pago** y confirme.

3.  Presione **Pagar en la pasarela** y complete el pago. El pago se acredita cuando la pasarela lo confirma; el comprobante queda en *Comprobantes*.

![Pago de cuotas desde el portal](106-pagar)

## 7.5 Comprobantes, solicitudes y ofertas

- **Comprobantes**: lista los pagos con su número, fecha, importe, medio y cuota. Cada comprobante se puede descargar o imprimir.

- **Mis solicitudes**: muestra el estado de cada solicitud de crédito y, si corresponde, la acción pendiente (por ejemplo, presentar documentación en la sucursal).

- **Refinanciaciones y ofertas**: muestra las propuestas de refinanciación y las ofertas de las campañas. En una oferta vigente, elija una de las alternativas y presione **Aceptar la oferta** (se genera la solicitud) o **Rechazar la oferta**.

![Comprobantes de pago del cliente](107-comprobantes)

## 7.6 Mi perfil

Muestra los datos registrados del cliente. Desde el perfil se puede:

- **Solicitar corrección de datos**: indica cómo pedir la corrección en la sucursal.

- **Modificar preferencias de comunicación**: otorgar o revocar el consentimiento para comunicaciones comerciales.

- **Cambiar correo electrónico**: se confirma desde el correo actual y luego se verifica el nuevo; hasta entonces sigue vigente el anterior.
- **Cambiar contraseña**: pide la contraseña actual y define una nueva con la misma política que al activar el acceso (2.8); cierra las demás sesiones abiertas.

![Perfil del cliente en el portal](110-perfil)

![El portal en un teléfono](112-portal-celular)

Si se intenta abrir una operación de otro cliente, el portal responde «No encontramos la información solicitada entre sus operaciones.» y el intento queda registrado.

## 7.7 Mis derechos sobre mis datos

Desde *Mi perfil* el cliente puede pedir ver, corregir, actualizar o suprimir sus datos personales, o que una persona revise una decisión automatizada. Es gratuito.

![Pedido de derechos sobre los datos personales en el portal](124-portal-derechos)

1.  Presione **Mis derechos sobre mis datos** en el inicio del portal o en el perfil.

2.  Elija el pedido y escriba el detalle (de 10 a 1.000 caracteres). Para la revisión de una decisión automatizada, elija la solicitud de crédito rechazada.

3.  Presione **Enviar solicitud**. La pantalla muestra el plazo de respuesta (10 días corridos para el acceso y la revisión; 5 días hábiles para la rectificación, la actualización y la supresión) y, cuando la entidad responde, la respuesta.

## 7.8 Política de tratamiento de datos y tema oscuro

La política de tratamiento de datos personales es una página pública, a la que se llega desde los formularios del pre-registro y del alta y desde el pie de las páginas: informa qué datos se tratan, con qué finalidad, cuánto tiempo se conservan, a quién se ceden y cómo ejercer los derechos de acceso, rectificación, actualización y supresión, e incluye la leyenda de la Agencia de Acceso a la Información Pública.

![Política de tratamiento de datos personales](128-politica-datos)

El portal también ofrece el tema oscuro con el botón **Tema oscuro** de su barra superior (2.9).

![Inicio del portal en tema oscuro](126-portal-tema-oscuro)

# 8. Procesos automáticos

Algunas tareas las realiza el sistema sin intervención del usuario. Sus resultados aparecen como cambios de estado, alertas o comunicaciones.

| **Proceso**             | **Frecuencia**  | **Qué hace**                                                                                                              |
|-------------------------|-----------------|---------------------------------------------------------------------------------------------------------------------------|
| Envío de comunicaciones | Cada minuto     | Envía los correos pendientes y reintenta los fallidos; si no puede enviarlos, alerta al Administrador.                    |
| Evaluación crediticia   | Cada 5 minutos  | Evalúa las solicitudes con el legajo verificado.                                                                          |
| Notificaciones de pago  | Cada minuto     | Registra los pagos electrónicos confirmados por la pasarela.                                                              |
| Conciliación de pagos   | Cada 30 minutos | Detecta pagos sin notificación y resuelve las incidencias.                                                                |
| Vencimientos            | Cada 15 minutos | Vence simulaciones, alternativas, aprobaciones, órdenes de pago, propuestas y solicitudes inactivas, y libera sus fondos; elimina los pre-registros sin completar con más de 90 días y alerta cuando vence el plazo de una solicitud de derechos. |
| Intereses punitorios    | Diario, 00:05   | Calcula los punitorios del día y actualiza el estado de los créditos en mora.                                             |
| Proyección de fondos    | Diario, 06:00   | Proyecta la disponibilidad y activa o cierra las campañas.                                                                |
| Cierre de campañas      | Cada 15 minutos | Cierra las campañas vencidas o con el capital asignado alcanzado.                                                         |
| Régimen informativo     | Diario, 07:00   | Genera el régimen del mes anterior desde el primer día hábil.                                                             |
| Copias de seguridad     | Diario, 02:00   | Genera la copia automática y depura las de más de 30 días.                                                                |

# 9. Estados principales

| **Objeto**                  | **Estados**                                                                                                                                                                                                                                                                            |
|-----------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Solicitud                   | Pendiente de verificación → Pendiente de evaluación → Pendiente de selección de plan → Aprobada pendiente de liquidación → Liquidada. También: Pendiente de documentación, Pendiente de contingencia, Pendiente de resolución, Devuelta para revisión, Rechazada, Cancelada y Vencida. |
| Crédito                     | Activo, En mora, Cancelado, Refinanciado y Revocado.                                                                                                                                                                                                                                   |
| Cuota                       | Pendiente, Vencida y Pagada; Sustituida (por una refinanciación) y Sin efecto (por una revocación).                                                                                                                                                                                    |
| Propuesta de refinanciación | Pendiente de resolución, Observada, Aprobada pendiente de aceptación, Aplicada, Rechazada, Cancelada y Vencida.                                                                                                                                                                        |
| Orden de pago electrónico   | Pendiente de confirmación, Confirmada, Rechazada, En conciliación y Vencida.                                                                                                                                                                                                           |
| Copia de seguridad          | Solicitada, En curso, Verificada, Fallida, Corrupta y Depurada.                                                                                                                                                                                                                        |

# 10. Mensajes frecuentes

| **Mensaje o situación**                               | **Qué hacer**                                                                                                                                  |
|-------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------|
| «Usuario o contraseña incorrectos.»                   | Revise el correo y la contraseña. Después de cinco intentos la cuenta se bloquea 15 minutos; use **¿Olvidó su contraseña?** si no la recuerda. |
| «La sesión finalizó por inactividad.»                 | Vuelva a iniciar sesión. El panel cierra la sesión a los 30 minutos sin uso y el portal, a los 15.                                             |
| «El enlace expiró o ya no es válido…»                 | Cada enlace sirve una vez y tiene vencimiento. Pida uno nuevo.                                                                                 |
| Acceso denegado                                       | La función no corresponde a su rol. Si la necesita, consulte al Administrador.                                                                 |
| «No tiene una caja abierta hoy…»                      | Abra la caja en *Mi caja* antes de cobrar o liquidar.                                                                                          |
| «No tiene una caja asignada y habilitada…»            | Solicite al Gerente la asignación de una caja.                                                                                                 |
| La solicitud no avanza después de verificar el legajo | La evaluación automática corre cada 5 minutos. Si la Central de Deudores no responde, la solicitud pasa a *Contingencias*.                     |
| «Falta la constancia firmada del contrato…»           | El Analista debe incorporar el contrato firmado antes de liquidar.                                                                             |
| «La aprobación venció sin desembolso…»                | La aprobación superó las 72 horas hábiles. La solicitud quedó vencida y debe iniciarse una nueva.                                              |
| «El registro … fue modificado por otra operación…»    | Otro usuario modificó el registro. Actualice la pantalla y repita el cambio.                                                                   |
| *Sistema en mantenimiento*                            | Se está restaurando una copia de seguridad. Espere a que finalice y vuelva a iniciar sesión.                                                   |
| «La contraseña actual no es correcta.» | Al cambiar la contraseña, escriba la actual tal como la usa para ingresar; si no la recuerda, cierre la sesión y use ¿Olvidó su contraseña?. |
| «No es posible obtener los datos de esta persona.» | El CUIL no figura en la Central de Deudores del BCRA o el servicio no respondió. Complete los datos manualmente. |

# 11. Glosario

| **Término**                 | **Significado**                                                                                                      |
|-----------------------------|----------------------------------------------------------------------------------------------------------------------|
| Alternativa de financiación | Combinación de importe y cuotas que el sistema propone según la capacidad de pago del cliente.                       |
| Capacidad de pago           | Parte de los ingresos declarados que puede destinarse a cuotas, menos las cuotas vigentes.                           |
| CFTEA                       | Costo financiero total efectivo anual: incluye interés, gastos e IVA.                                                |
| Central de Deudores         | Base del BCRA con la situación crediticia de las personas en el sistema financiero (situaciones 1 a 6).              |
| Concepto no capitalizable   | Punitorios y su IVA de una deuda refinanciada, que se cobran aparte del capital y no generan interés.                |
| Conciliación                | Comparación, al cerrar la caja, de lo registrado con lo efectivamente acreditado por cada medio.                     |
| Contingencia                | Evaluación manual que se realiza cuando la Central de Deudores no responde.                                          |
| Intereses punitorios        | Intereses por mora sobre el capital vencido, a partir del primer día de atraso una vez superada la tolerancia.       |
| Legajo                      | Conjunto de documentos del cliente y de sus solicitudes.                                                             |
| Neto a desembolsar          | Importe del crédito menos el gasto de otorgamiento y su IVA.                                                         |
| Saldo a favor               | Importe pagado de más o de un cobro anulado, que se aplica a cuotas o se devuelve.                                   |
| Sistema francés             | Sistema de amortización con cuota pura constante, en el que el interés disminuye y el capital aumenta en cada cuota. |
| TEA / TNA                   | Tasa efectiva anual / tasa nominal anual.                                                                            |
| Tolerancia                  | Días posteriores al vencimiento durante los cuales no se exigen intereses punitorios.                                |
