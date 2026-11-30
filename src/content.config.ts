import { defineCollection } from 'astro:content';
import { z } from 'astro/zod';
import { file } from 'astro/loaders';

const projects = defineCollection({
  loader: file('src/data/projects.json'),
  schema: z.object({
    id: z.enum(['infl0', 'fachliche-modelle', 'leguli', 'vereins-it']),
    order: z.number().int().nonnegative(),
    title: z.string().min(1),
    eyebrow: z.string().min(1),
    lead: z.string().nullable(),
    paragraphs: z.array(z.string().min(1)).min(1),
    tags: z.array(z.string().min(1)),
    details: z.array(z.object({ title: z.string(), paragraphs: z.array(z.string()) })),
    link: z.object({ href: z.url(), label: z.string() }).nullable(),
  }),
});
export const collections = { projects };
