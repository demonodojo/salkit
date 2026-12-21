# salkit

Librería de utilidades para [Sal](../sal): JSON, regex, glob, HTTP, procesos, ficheros, base64 y frontmatter. Está pensada para `supercoder-sal` y no depende de nada fuera de `std/io`.

## Uso

```toml
# Sal.toml del proyecto
[dependencies]
io = { std = "io" }
salkit = { git = "https://github.com/demonodojo/salkit", version = "0.2" }   # o { path = "../salkit" }
```

`version` es un requisito semver (`0.2` ≡ `^0.2`, es decir `>=0.2.0, <0.3.0`) que `sal fetch` resuelve contra los tags `vX.Y.Z` del repositorio y fija en `Sal.lock`.

## Versiones

Cada versión es un tag ligero `vX.Y.Z` cuyo número coincide con `version` de `Sal.toml`. Para publicar, sube la versión en un PR y fusiónalo en `main` cuando las pruebas pasen. El CI de `main` vuelve a ejecutar las pruebas y publica automáticamente el tag ligero y la release de GitHub para el SHA probado, con notas generadas. No hay que crear ni empujar el tag a mano.

Si la versión ya está publicada o es anterior a una publicada, no se crea otra release. Si el CI falla, no publica; un push posterior que pase las pruebas puede publicar la versión pendiente. Las versiones con sufijo SemVer se publican como prereleases.

Mientras sea `0.x`, un cambio de minor (`0.2` → `0.3`) puede romper la API; los parches (`0.2.x`) solo corrigen.

```bash
sal install        # enlaza sal_modules/io y sal_modules/salkit
```

```sal
import "salkit/json.sal"

fn main() -> Int ! alloc
    d = json_parse(&"{\"a\":[1,2]}")
    json_int(&d, json_path(&d, json_root(&d), &"a.1"))   # 2
```

## Módulos

| Módulo | Prefijo | Contenido |
|---|---|---|
| `int.sal` | `sk_` | `sk_parse_int`, `sk_parse_hex`, `sk_is_int` |
| `strbuf.sal` | `sk_` | búsqueda (`sk_index_of`), `trim`, `replace_all`, `List[String]` (`sk_sl_*`), `split_lines`, `join`, ordenación, `sk_truncate_middle` |
| `json.sal` | `json_`, `jb_` | `JsonDoc` con dueño, `json_get/at/path/len/str/int`, `json_dump`, `json_quote`, constructores `jb_obj/jb_arr/jb_kv` |
| `regex.sal` | `regex_` | NFA tipo Pike (tiempo lineal): `. [] \d \w \s \b ^ $ \| () * + ? {n,m}` |
| `glob.sal` | `glob_` | `*`, `**`, `?`, `[a-z]`, `{a,b}` |
| `io_buffer.sal` | `IoBuffer` | lectura/escritura tipada y copias de rangos con dueño; encapsula punteros de I/O |
| `fsx.sal` | `fsx_` | leer/escribir/añadir, `list_dir`, `walk` con ignorados |
| `proc.sal` | `proc_` | ejecutar con stdout+stderr mezclados, timeout con SIGKILL, recorte cabeza+cola |
| `http.sal` | `http_` | HTTP/1.1 plano: `Authorization`, chunked, `Content-Length`, plazo total; flujo `HttpStream` |
| `base64.sal` | `b64_` | `b64_encode` |
| `frontmatter.sal` | `fm_` | cabecera `---` YAML sencilla → documento JSON |

Los resultados con dueño son structs (`ProcResult`, `HttpResult`, `Frontmatter`, `JsonDoc`, `HttpStream`, `Regex`): se mueven por valor y se liberan al salir de ámbito. Los lectores los reciben prestados (`&T` / `&mut T`). JSON almacena nodos `JsonNode` en `List[JsonNode]`; las API nuevas de navegación usan `JsonNodeId` y `Option[JsonNodeId]`. Regex usa `RxAstNode`, `RxInstruction`, `RxClass`, `RxRange` y `Option[RegexSpan]`. El parser de frontmatter usa `FmCursor` en vez de una lista de un elemento. Los índices de arena quedan internos o en los adaptadores históricos. Las listas de cadenas son `List[String]`, no asas `vec`. `FsPath` expone entradas `FsEntry`, inodos `FsInode` y lectura con `OwnedFd`. `ProcCommand` encapsula los argumentos y el directorio de trabajo. Los descriptores `Fd` sin dueño quedan en el límite ABI y los adaptadores históricos (`fsx_open_write`, `fsx_write_fd`, `http_connect`, `http_send_all`).

## API tipada (SAL 0.9.1)

Usa constructores estáticos y métodos sobre valores con dueño:

```sal
import "salkit/json.sal"
import "salkit/regex.sal"

fn main() -> Int ! alloc
    doc = JsonDoc.parse(&"{\"a\":2}")
    root = doc.root_index()
    regex = Regex.compile(&"a+", 0)
    doc.get_int(root, &"a") + regex.test(&"aaa")
```

Para distinguir una ausencia de un índice válido, usa `doc.root_node()`, `doc.member(id, &key)` y `doc.element(id, index)`. `Regex.find_span` devuelve `Option[RegexSpan]`. `HttpResult` y `HttpStream` implementan el protocolo `HttpResponse` y comparten su método provisto `is_success()`; `HttpStream.close()` es idempotente y su `Drop` cierra automáticamente el descriptor. Usa `HttpStream.read_line()` para obtener `Option[String]` sin un centinela de fin de flujo. Los accesores anteriores se conservan como adaptadores para consumidores existentes.

**Limitación de SAL 0.9.1:** el despacho estático de `HttpResponse` se prueba para ambos structs. La coerción a `&any[HttpResponse]` desde otro módulo genera un símbolo vtable indefinido en LLVM (`sal_vtable_HttpResult_HttpResponse`); el reproductor independiente está en `tests/known/http_response_any.sal`. No se ofrece ese camino como compatible hasta corregir el compilador.

## Desarrollo

Salkit se comprueba con Sal **v0.9.1**. Instala esa versión del compilador y asegúrate de que `sal --version` muestra `sal 0.9.1`; una instalación antigua puede no disponer de `install` o `test`. La integración continua compila esa versión desde el repositorio de Sal.

```bash
sal install && sal test      # tests/sal/test_*.sal; el de http lanza un servidor Python local
```

Trampas del compilador Sal que condicionan el estilo del código:

- Memoria al estilo Rust: un valor con dueño se mueve; se presta con `&T`/`&mut T`; la copia profunda es `.clone()`. No hay modos `borrow`/`take`/`keep`.
- Un accesor de campo `String` debe devolver `&String` o un `.clone()`; no devolver el campo por valor si el struct se sigue usando.
- Una función no puede devolver `&Struct` (solo `&String`): el puntero sale inválido. Presta el campo en el sitio (`&fm.doc`).
- `Path.new` toma `String` por valor: desde un `&String` hay que clonar (`Path.new(path.clone())`).
- **No reasignes una variable ya definida dentro de una rama que termina en `return`**: el valor se filtra y un `phi` posterior queda sin definir (`E_INTERNAL: use of undefined value`). Usa nombres temporales propios en esas ramas.
- Un brazo de `match` en la misma línea es una expresión; sobre `Int`, el `match` debe devolver un valor y la asignación va fuera.
- `on` y `from` son palabras reservadas. No hay `break`: usa una bandera en el `while`.
- `x = x + ...` añade en sitio (amortizado); `f(acc + x)` copia cada vez.
