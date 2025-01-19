<template>
  <div id="monaco-editor" :style="{ height: `${height}px` }" />
</template>
<script setup lang="ts">
import * as monaco from 'monaco-editor';
import { onMounted, onBeforeUnmount, watch } from 'vue';

const props = defineProps({
  value: {
    type: String,
    default: ''
  },
  language: {
    type: String,
    default: 'yaml'
  },
  theme: {
    type: String,
    default: 'vs-dark'
  },
  height: {
    type: Number,
    default: 300
  }
});

const emit = defineEmits(['update:value']);
let editor: monaco.editor.IStandaloneCodeEditor | null = null;

onMounted(() => {
  editor = monaco.editor.create(document.getElementById('monaco-editor')!, {
    value: props.value,
    language: props.language,
    theme: props.theme,
    automaticLayout: true,
    minimap: { enabled: false }
  });

  editor.onDidChangeModelContent(() => {
    emit('update:value', editor?.getValue());
  });
});

watch(
  () => props.value,
  (newValue) => {
    if (editor && newValue !== editor.getValue()) {
      editor.setValue(newValue);
    }
  }
);

onBeforeUnmount(() => {
  if (editor) {
    editor.dispose();
  }
});
</script>
