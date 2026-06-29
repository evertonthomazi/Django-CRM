import { sentrySvelteKit } from "@sentry/sveltekit";
import tailwindcss from '@tailwindcss/vite';
import { sveltekit } from '@sveltejs/kit/vite';
import { paraglideVitePlugin } from '@inlang/paraglide-js';
import { defineConfig, loadEnv } from 'vite';

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), '');
  return {
    plugins: [
      paraglideVitePlugin({
        project: './project.inlang',
        outdir: './src/lib/paraglide',
        strategy: ['cookie', 'preferredLanguage', 'baseLocale']
      }),
      sentrySvelteKit({
        org: "micropyramid-fa",
        project: "bottlecrm-app",
        sourceMapsUploadOptions: {
          authToken: env.SENTRY_AUTH_TOKEN
        },
        autoUploadSourceMaps: !!env.PUBLIC_SENTRY_DSN
      }), tailwindcss(), sveltekit()],
  };
});
