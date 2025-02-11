<script setup>
import { ref } from 'vue';

const lines = ref('M1,3,5,3.0,24\nM2,7,13,1.9,33\nM3,2,6,3.2,27');
const rows = ref([]);
const error = ref('');
const report = ref(null);

async function call(path, body) {
  error.value = '';
  const res = await fetch('/api' + path, body && { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body) });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) { error.value = typeof data.detail === 'string' ? data.detail : 'entrada inválida'; return null; }
  return data;
}

async function rank() {
  const items = lines.value.trim().split('\n').map((l) => {
    const [id, p, d, e, t] = l.split(',');
    return { id, matriz: { paridade: +p, dias_desmame_cio: +d, escore_corporal: +e, temperatura_c: +t } };
  });
  rows.value = (await call('/rank', items)) ?? [];
}
const golden = async () => (rows.value = (await call('/golden')) ?? []);
const loadReport = async () => (report.value = await call('/report'));
</script>

<template>
  <h1>Matrizes por prioridade</h1>
  <p>id, paridade, dias desmame-cio, escore, temperatura</p>
  <textarea v-model="lines" rows="5" aria-label="Matrizes"></textarea>
  <button @click="rank">Priorizar</button>
  <button @click="golden">Ler golden table (Databricks)</button>
  <button @click="loadReport">Relatório do modelo</button>
  <p class="err">{{ error }}</p>
  <table v-if="rows.length">
    <tr><th>Matriz</th><th>Fecundação</th><th>Situação</th></tr>
    <tr v-for="r in rows" :key="r.id"><td>{{ r.id }}</td><td>{{ Math.round(r.prob_fecundacao * 100) }}%</td><td>{{ r.alerta ? 'atenção' : 'ok' }}</td></tr>
  </table>
  <pre v-if="report">{{ report }}</pre>
</template>
