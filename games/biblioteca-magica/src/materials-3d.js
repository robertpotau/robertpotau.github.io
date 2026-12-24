// © 2026 Robert Potau Nuñez. Tots els drets reservats / All rights reserved. Vegeu LICENSE.
// Materials de la biblioteca 3D dibuixats amb un shader propi (cap imatge): fusta, pedra i llibres enquadernats.
// Actius per defecte. Amb ?materials=classics (o sense WebGL2) es veuen els materials d'abans de la v1.18.0.
(function () {
  "use strict";

  // soroll suau en 2D, i relleu a partir d'una alçada en metres (inclina la normal segons el pendent de l'alçada en pantalla)
  const COMU = `
    float mAtzar(vec2 p) { return fract(sin(dot(p, vec2(41.37, 289.11))) * 9173.531); }
    uniform sampler2D mTaula; // 256 x 256 valors a l'atzar: una sola lectura per soroll, molt més ràpid que calcular-lo
    float mSoroll(vec2 p) {
      vec2 i = floor(p), f = p - i;
      return texture2D(mTaula, (i + f * f * (3.0 - 2.0 * f) + 0.5) / 256.0).r;
    }
    vec3 mRelleu(vec3 n, vec3 pos, float alt, float cara) {
      vec3 dx = dFdx(pos), dy = dFdy(pos);
      vec3 a = cross(dy, n), b = cross(n, dx);
      float det = dot(dx, a) * cara;
      return normalize(abs(det) * n - sign(det) * (dFdx(alt) * a + dFdy(alt) * b));
    }
    float mAlt = 0.0;
    float mAspre = 0.8;
    float mMetall = 0.0;
  `;

  // Fusta «massissa»: cada post és un tros tallat d'un tronc. Els anells es calculen en 3D a partir de la distància al cor
  // del tronc; per això la veta segueix la post, no es repeteix i continua als cantells.
  const FUSTA = `
    varying vec3 vVeta;   // x: al llarg de la post; y, z: a través (metres)
    varying vec3 vMeitat; // mitja mida de la post, en el mateix ordre
    varying float vLlavor;
    vec3 mFusta() {
      vec3 q = vVeta;
      float s = vLlavor;
      vec2 c = q.yz + vec2(mAtzar(vec2(s, 1.0)) * 0.24 - 0.12, 0.05 + 0.16 * mAtzar(vec2(s, 2.0)));
      float l = q.x + s * 3.7;
      c += 0.05 * (vec2(mSoroll(vec2(l * 1.1, s)), mSoroll(vec2(l * 1.1, s + 31.0))) - 0.5);
      float r = length(c) + 0.012 * (mSoroll(vec2(l * 2.6, (q.y - q.z) * 14.0 + s)) - 0.5);
      float an = r * 46.0;
      float f = fract(an), amp = fwidth(an);
      float anell = smoothstep(0.0, 0.8, f) * (1.0 - smoothstep(0.86, 1.0, f));
      anell *= 0.65 + 0.35 * mAtzar(vec2(floor(an), s));
      anell = mix(anell, 0.36, smoothstep(0.16, 0.6, amp)); // de lluny, els anells es fonen en comptes de fer pampallugues

      float t = q.y + q.z * 1.31;
      float ampFi = fwidth(t);
      float fibra = mix(mSoroll(vec2(l * 5.0, t * 230.0)), 0.5, smoothstep(0.0025, 0.006, ampFi));
      float porus = smoothstep(0.7, 0.92, mSoroll(vec2(l * 17.0, t * 360.0))) * (1.0 - smoothstep(0.0015, 0.004, ampFi));
      float taca = mSoroll(vec2(l * 1.7, t * 5.0 + s));

      vec3 col = mix(vec3(0.565, 0.362, 0.203), vec3(0.355, 0.208, 0.112), anell);
      col *= 0.90 + 0.20 * fibra;
      col *= 1.0 - 0.22 * porus;
      col *= (0.84 + 0.26 * taca) * (0.88 + 0.22 * mAtzar(vec2(s, 5.0)));

      // cantells gastats: distància a l'aresta més propera (sobre una cara, una de les tres distàncies sempre és 0)
      vec3 d = vMeitat - abs(q);
      float aresta = d.x + d.y + d.z - min(d.x, min(d.y, d.z)) - max(d.x, max(d.y, d.z));
      float gast = 1.0 - smoothstep(0.0, 0.004 + 0.009 * mSoroll(vec2(l * 11.0, s + 9.0)), aresta);
      col = mix(col, col * 1.3 + vec3(0.045, 0.03, 0.015), gast * 0.65);

      mAlt = -0.0005 * anell + 0.0002 * fibra - 0.0003 * porus - 0.0022 * (1.0 - smoothstep(0.0, 0.007, aresta));
      mAspre = 0.56 + 0.22 * anell + 0.12 * porus;
      return col;
    }
  `;

  // Paret de pedra: filades d'alçada desigual amb pedres d'amplada desigual, vores arrodonides i morter enfonsat.
  const PEDRA = `
    varying vec2 vMur; // metres
    float mJunta(float i, float fila) { return i + 0.5 * (mAtzar(vec2(i, fila)) - 0.5); }
    vec3 mPedra() {
      const float MODUL = 0.44, AMPLE = 0.42;
      vec2 p = vMur;
      float k = floor(p.y / MODUL), fy = p.y / MODUL - k;
      float tall = 0.5 + 0.26 * (mAtzar(vec2(k, 3.0)) - 0.5);
      float dalt = step(tall, fy);
      float fila = k * 2.0 + dalt;
      float y0 = dalt * tall, y1 = mix(tall, 1.0, dalt);

      float u = p.x / AMPLE + mAtzar(vec2(fila, 8.0)) * 5.0;
      float i = floor(u);
      if (u < mJunta(i, fila)) i -= 1.0;
      else if (u >= mJunta(i + 1.0, fila)) i += 1.0;
      float x0 = mJunta(i, fila), x1 = mJunta(i + 1.0, fila);

      vec2 cen = vec2(u - 0.5 * (x0 + x1), 0.0) * AMPLE + vec2(0.0, (fy - 0.5 * (y0 + y1)) * MODUL);
      vec2 mig = 0.5 * vec2((x1 - x0) * AMPLE, (y1 - y0) * MODUL) - 0.009;
      const float RODO = 0.032;
      vec2 e = abs(cen) - mig + RODO;
      float d = length(max(e, 0.0)) + min(max(e.x, e.y), 0.0) - RODO;
      d += 0.016 * (mSoroll(p * 13.0) - 0.5);

      float id = mAtzar(vec2(i, fila + 50.0));
      float gros = mSoroll(p * 6.0 + id * 40.0), fi = mSoroll(p * 34.0), gra = mSoroll(p * 120.0);
      vec3 col = mix(vec3(0.42, 0.37, 0.32), vec3(0.50, 0.41, 0.30), id);
      col = mix(col, vec3(0.33, 0.33, 0.34), step(0.72, mAtzar(vec2(i, fila + 90.0))) * 0.7);
      col *= 0.62 + 0.34 * gros + 0.22 * fi + 0.12 * gra;
      float dins = 1.0 - smoothstep(-0.010, 0.002, d);
      col = mix(vec3(0.17, 0.145, 0.12) * (0.8 + 0.4 * gra), col, dins);

      mAlt = 0.020 * (1.0 - smoothstep(-0.034, 0.002, d)) + dins * (0.008 * gros + 0.0035 * fi) + 0.0007 * gra;
      mAspre = 0.94;
      return col;
    }
  `;

  // Llibres de farciment: un sol dibuix per a tots. De la llavor de cada llibre surten el teixuet, els nervis, els filets daurats
  // i el títol; per dalt i per baix s'hi veuen les pàgines entre les tapes.
  const LLIBRE = `
    varying vec3 vPos;    // metres, des del centre del llibre (x: gruix, y: alçada, z: cap al lector)
    varying vec3 vMida;   // metres
    varying vec3 vCara;   // cara del llibre abans de col·locar-lo
    varying float vLl;    // llavor, de 0 a 1
    float mFilet(float d, float mig, float px) { return 1.0 - smoothstep(mig - px * 0.5, mig + px * 0.5 + 0.0004, abs(d)); }
    vec3 mLlibre(vec3 base) {
      vec3 mig = vMida * 0.5, d = mig - abs(vPos);
      float s = floor(vLl * 997.0);
      vec2 q = vec2(vPos.x + vPos.z, vPos.y);
      float px = max(fwidth(q.x), fwidth(q.y));
      float lluny = smoothstep(0.0015, 0.005, px);
      float gra = mix(mSoroll(q * 380.0 + s), 0.5, lluny);
      float taca = mSoroll(q * vec2(13.0, 8.0) + s * 3.1);
      vec3 pell = base * (0.80 + 0.34 * taca) * (0.92 + 0.16 * gra);
      vec3 col = pell;
      mAspre = 0.56 + 0.18 * gra;
      mAlt = 0.0005 * gra;

      if (abs(vCara.y) > 0.5) {
        // tall de les pàgines, una mica enfonsat entre les tapes i el llom
        float dins = smoothstep(0.003, 0.0055, d.x) * smoothstep(0.010, 0.015, mig.z - vPos.z - vMida.z * 0.07);
        float fulls = mix(mSoroll(vec2(vPos.x * 900.0, vPos.z * 7.0 + s)), 0.5, smoothstep(0.001, 0.003, fwidth(vPos.x)));
        vec3 paper = vec3(0.78, 0.69, 0.50) * (0.70 + 0.34 * fulls) * (0.88 + 0.2 * mAtzar(vec2(s, 4.0)));
        paper *= 0.62 + 0.38 * smoothstep(0.004, 0.012, d.x);
        col = mix(pell, paper, dins);
        mAspre = mix(mAspre, 0.95, dins);
      } else if (vCara.z > 0.5) {
        float y = vPos.y + mig.y, estil = mAtzar(vec2(s, 1.0)), or = 0.0;
        vec3 fosc = base * 0.42;
        if (estil < 0.62) {
          // enquadernació amb nervis: relleus horitzontals amb un filet daurat a banda i banda
          float n = 3.0 + floor(mAtzar(vec2(s, 2.0)) * 3.0), pas = vMida.y * 0.76 / (n - 1.0);
          float k = clamp(floor((y - vMida.y * 0.12) / pas + 0.5), 0.0, n - 1.0);
          float dn = y - vMida.y * 0.12 - k * pas;
          float nervi = 1.0 - smoothstep(0.0025, 0.0075, abs(dn));
          mAlt += 0.0035 * nervi;
          col *= 1.0 + 0.16 * nervi - 0.22 * (1.0 - smoothstep(0.0, 0.006, abs(abs(dn) - 0.010)));
          if (mAtzar(vec2(s, 3.0)) < 0.7) or = mFilet(abs(dn) - 0.0125, 0.0013, px);
          // teixuet: el requadre de color amb el títol, entre els dos nervis de dalt
          float c = y - vMida.y * 0.12 - (n - 1.5) * pas, alt = pas * 0.5 - 0.017;
          if (mAtzar(vec2(s, 6.0)) < 0.75 && alt > 0.008 && abs(c) < alt) {
            float tria = mAtzar(vec2(s, 7.0));
            col = mix(tria < 0.4 ? vec3(0.30, 0.07, 0.06) : tria < 0.7 ? vec3(0.06, 0.12, 0.09) : vec3(0.08, 0.07, 0.07), fosc, 0.25) * (0.9 + 0.2 * gra);
            float linia = abs(c) - 0.0065;
            float lletres = smoothstep(0.32, 0.55, mSoroll(vec2(vPos.x * 240.0, s + step(0.0, c) * 9.0)));
            float ample = mig.x * (0.45 + 0.3 * mAtzar(vec2(s, 8.0 + step(0.0, c))));
            or = max(or, mFilet(linia, 0.0026, px) * lletres * step(abs(vPos.x), ample));
          }
        } else {
          // tela llisa: dos filets dalt i baix i el títol escrit al llarg del llom
          float v = min(y, vMida.y - y);
          or = max(mFilet(v - 0.030, 0.0020, px), mFilet(v - 0.040, 0.0010, px));
          float llarg = vMida.y * (0.16 + 0.12 * mAtzar(vec2(s, 9.0)));
          float lletres = smoothstep(0.30, 0.52, mSoroll(vec2(vPos.y * 210.0, s))) * step(0.22, mSoroll(vec2(vPos.y * 34.0, s + 5.0)));
          or = max(or, mFilet(vPos.x, min(0.007, mig.x * 0.3), px) * lletres * step(abs(vPos.y), llarg));
        }
        or *= 0.62 + 0.38 * taca; // l'or també es gasta
        col = mix(col, vec3(0.80, 0.58, 0.24), or);
        mAspre = mix(mAspre, 0.36, or);
        mMetall = 0.35 * or;
        mAlt += 0.0004 * or;
      }

      // cantells pelats, i una mica d'ombra on el llibre toca la lleixa
      float vora = d.x + d.y + d.z - min(d.x, min(d.y, d.z)) - max(d.x, max(d.y, d.z));
      float gast = (1.0 - smoothstep(0.0, 0.0015 + 0.006 * mSoroll(vec2(q.y * 55.0, q.x * 55.0 + s)), vora)) * step(abs(vCara.y), 0.5);
      col = mix(col, base * 1.25 + vec3(0.10, 0.075, 0.05), gast * 0.45);
      col *= 0.68 + 0.32 * smoothstep(0.0, 0.05, vPos.y + mig.y);
      return col;
    }
  `;

  // Llibres jugables: es queden els seus dibuixos (títol, emoji) i s'hi afegeix gra de pell i daurats amb relleu i brillantor.
  const PELL = `
    varying vec3 vPell; // metres
    vec3 mPell(vec3 base) {
      vec2 q = vec2(vPell.x + vPell.z, vPell.y);
      float px = max(fwidth(q.x), fwidth(q.y)), lluny = smoothstep(0.0015, 0.005, px);
      float gra = mix(mSoroll(q * 420.0) * 0.65 + mSoroll(q * 900.0) * 0.35, 0.5, lluny);
      float or = smoothstep(0.62, 0.80, base.r) * smoothstep(0.24, 0.40, base.r - base.b);
      mAspre = mix(0.50 + 0.22 * gra, 0.34, or);
      mMetall = 0.30 * or;
      mAlt = 0.0004 * gra + 0.0005 * or;
      return base * mix((0.88 + 0.22 * mSoroll(q * 11.0)) * (0.90 + 0.20 * gra), 1.0, or);
    }
  `;

  function creaTaula(THREE) {
    const N = 256, d = new Uint8Array(N * N);
    let a = 20261223;
    for (let i = 0; i < d.length; i++) { a = (Math.imul(a, 1664525) + 1013904223) >>> 0; d[i] = a >>> 24; }
    const t = new THREE.DataTexture(d, N, N, THREE.RedFormat, THREE.UnsignedByteType);
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.minFilter = t.magFilter = THREE.LinearFilter;
    t.needsUpdate = true;
    return t;
  }

  function connecta(taula, mat, clau, capVertex, cosVertex, glsl, crida) {
    mat.onBeforeCompile = (s) => {
      s.uniforms.mTaula = { value: taula };
      s.vertexShader = s.vertexShader
        .replace("#include <common>", () => "#include <common>\n" + capVertex)
        .replace("#include <begin_vertex>", () => "#include <begin_vertex>\n" + cosVertex);
      s.fragmentShader = s.fragmentShader
        .replace("#include <common>", () => "#include <common>\n" + COMU + glsl)
        .replace("#include <color_fragment>", () => "#include <color_fragment>\ndiffuseColor.rgb = " + crida + ";")
        .replace("#include <roughnessmap_fragment>", () => "#include <roughnessmap_fragment>\nroughnessFactor = mAspre;")
        .replace("#include <metalnessmap_fragment>", () => "#include <metalnessmap_fragment>\nmetalnessFactor = mMetall;")
        .replace("#include <normal_fragment_maps>", () => "#include <normal_fragment_maps>\nnormal = mRelleu(normal, -vViewPosition, mAlt, faceDirection);");
    };
    mat.customProgramCacheKey = () => clau;
    mat.needsUpdate = true;
  }

  // cada post sap cap on va la veta (el costat més llarg), quant mesura i quin tros de tronc li toca
  function marcaPost(THREE, malla, llavor) {
    const { width, height, depth } = malla.geometry.parameters;
    const mides = [width, height, depth];
    const eix = mides.indexOf(Math.max(...mides));
    const ordre = [eix, ...[0, 1, 2].filter((k) => k !== eix)];
    const pos = malla.geometry.attributes.position, n = pos.count;
    const veta = new Float32Array(n * 4), meitat = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) {
      const v = [pos.getX(i), pos.getY(i), pos.getZ(i)];
      veta.set([v[ordre[0]], v[ordre[1]], v[ordre[2]], llavor], i * 4);
      meitat.set(ordre.map((k) => mides[k] / 2), i * 3);
    }
    malla.geometry.setAttribute("veta", new THREE.BufferAttribute(veta, 4));
    malla.geometry.setAttribute("meitat", new THREE.BufferAttribute(meitat, 3));
  }

  let taula = null; // la taula de soroll, compartida per tots els materials

  window.MATERIALS_3D = {
    actiu: (renderer) => renderer.capabilities.isWebGL2 && new URLSearchParams(location.search).get("materials") !== "classics",

    // Llibres de farciment. Cada dada: {x, y, z (centre), sx, sy, sz (mides), c (color), gir (angle, en radians, o cap)}.
    llibres(THREE, dades) {
      taula = taula || creaTaula(THREE);
      // un cub unitari amb el llom arrodonit: el centre de la cara de davant surt més que les vores
      const geo = new THREE.BoxGeometry(1, 1, 1, 10, 1, 1), pos = geo.attributes.position;
      const cares = new Float32Array(geo.attributes.normal.array); // abans de corbar-la, per saber de quina cara és cada punt
      for (let i = 0; i < pos.count; i++) if (pos.getZ(i) > 0.49) pos.setZ(i, 0.5 - 0.07 * Math.pow(2 * pos.getX(i), 2));
      geo.computeVertexNormals();
      geo.setAttribute("cara", new THREE.BufferAttribute(cares, 3));
      geo.setAttribute("llavor", new THREE.InstancedBufferAttribute(new Float32Array(dades.map((d, i) => (i * 0.61803) % 1)), 1));
      const mat = new THREE.MeshStandardMaterial({ roughness: 0.6 });
      connecta(taula, mat, "bib-llibre",
        "attribute vec3 cara; attribute float llavor; varying vec3 vPos; varying vec3 vMida; varying vec3 vCara; varying float vLl;",
        "vMida = vec3(length(instanceMatrix[0].xyz), length(instanceMatrix[1].xyz), length(instanceMatrix[2].xyz)); vPos = position * vMida; vCara = cara; vLl = llavor;",
        LLIBRE, "mLlibre(diffuseColor.rgb)");
      const inst = new THREE.InstancedMesh(geo, mat, dades.length);
      const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), p = new THREE.Vector3(), s = new THREE.Vector3(), c = new THREE.Color();
      dades.forEach((d, i) => {
        q.setFromEuler(e.set(0, d.girY || 0, d.gir || 0, "YXZ"));
        inst.setMatrixAt(i, m4.compose(p.set(d.x, d.y, d.z), q, s.set(d.sx, d.sy, d.sz)));
        inst.setColorAt(i, c.set(d.c));
      });
      inst.castShadow = inst.receiveShadow = true;
      return inst;
    },

    // Pell i daurats per als materials d'un llibre jugable
    pell(THREE, mats) {
      taula = taula || creaTaula(THREE);
      mats.forEach((mat) => connecta(taula, mat, "bib-pell" + (mat.map ? "-dibuix" : ""), "varying vec3 vPell;", "vPell = position;", PELL, "mPell(diffuseColor.rgb)"));
    },

    // Corba el llom (la cara -x d'una capsa) cap enfora, com el d'un llibre de debò
    corbaLlom(geo, surt) {
      const { width, depth } = geo.parameters, pos = geo.attributes.position;
      for (let i = 0; i < pos.count; i++) if (pos.getX(i) < 0) pos.setX(i, -width / 2 - surt * (1 - Math.pow(2 * pos.getZ(i) / depth, 2)));
      geo.computeVertexNormals();
      return geo;
    },

    // Canvia tota la fusta de la sala (el que porta la textura texFusta) i la paret del fons. Retorna quantes posts ha canviat.
    aplica({ THREE, sala, texFusta, paret }) {
      taula = taula || creaTaula(THREE);
      // els llibres de farciment es dibuixen primer: així no es calcula la fusta que queda tapada
      sala.traverse((m) => { if (m.isInstancedMesh) m.renderOrder = -1; });
      const posts = [];
      sala.traverse((m) => { if (m.isMesh && m.material.map === texFusta) posts.push(m); });
      posts.forEach((m, i) => marcaPost(THREE, m, i + 1));
      new Set(posts.map((m) => m.material)).forEach((mat) => { mat.map = null; connecta(taula, mat, "bib-fusta",
        "attribute vec4 veta; attribute vec3 meitat; varying vec3 vVeta; varying vec3 vMeitat; varying float vLlavor;",
        "vVeta = veta.xyz; vLlavor = veta.w; vMeitat = meitat;", FUSTA, "diffuseColor.rgb * mFusta()"); });
      paret.material.map = null;
      connecta(taula, paret.material, "bib-pedra", "varying vec2 vMur;", "vMur = position.xy;", PEDRA, "mPedra()");
      return posts.length;
    },
  };
})();
