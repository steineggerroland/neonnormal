import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';
import playformCompress from '@playform/compress';
import mailObfuscation from 'astro-mail-obfuscation';
export default defineConfig({
  site: 'https://neonnormal.eu',
  output: 'static',
  devToolbar: { enabled: false },
  integrations: [sitemap(), mailObfuscation(), playformCompress()],
});
