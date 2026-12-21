import { createResource } from "frappe-ui";
import { type Ref, watch } from "vue";
//// Neoffice — added: __() import so this store's strings can enter the French catalogue; .ts literals were invisible to the extractor before this commit (79c105405 "feat(i18n): the TypeScript strings enter the catalogue — 1311 / 1311")
import { __ } from "@/translation";

// Title
export const newArticle = createResource({
  url: "frappe.client.insert",
  makeParams({ title, content, category }) {
    return {
      doc: {
        doctype: "HD Article",
        title,
        content,
        category,
      },
    };
  },
  validate({ doc }) {
    //// Neoffice — upstream wrote these validation messages in plain English (shown to the person who
    //// submits); wrapped so the French catalogue reaches them (same pass as 71a5669d9). They run at
    //// submit time, not at import.
    if (!doc.title) throw __("Title is required");
    if (!doc.content) throw __("Content is required");
  },
});

export const updateRes = createResource({
  url: "frappe.client.set_value",
});

export const deleteArticles = createResource({
  url: "helpdesk.api.knowledge_base.delete_articles",
  makeParams({ articles }) {
    return {
      articles,
    };
  },
  validate({ articles }) {
    //// Neoffice — validation message wrapped (see newArticle above)
    if (!articles) throw __("Articles are required");
  },
});

// Category
export const newCategory = createResource({
  url: "helpdesk.api.knowledge_base.create_category",
  makeParams({ title, description, icon, parent }) {
    return {
      title,
      description,
      icon,
      parent,
    };
  },
  validate({ title }) {
    //// Neoffice — validation message wrapped (see newArticle above)
    if (!title) throw __("Title is required");
  },
});

export const updateCategory = createResource({
  url: "frappe.client.set_value",
  validate({ fieldname }) {
    //// Neoffice — validation message wrapped (see newArticle above)
    if (!fieldname.category_name) throw __("Title is required");
  },
});

export const categoryOptions = createResource({
  url: "helpdesk.api.knowledge_base.get_category_options",
});

export const categoryDeleteSummary = createResource({
  url: "helpdesk.api.knowledge_base.get_category_delete_summary",
});

export const deleteCategory = createResource({
  url: "helpdesk.api.knowledge_base.delete_category",
});

export const moveToCategory = createResource({
  url: "helpdesk.api.knowledge_base.move_to_category",
  makeParams({ category, articles }) {
    return {
      category,
      articles,
    };
  },
  //// Neoffice — wrapped in __() so the French catalogue can translate it; .ts literals were invisible to the extractor before this commit (79c105405 "feat(i18n): the TypeScript strings enter the catalogue — 1311 / 1311")
  validate({ category, articles }) {
    if (!category) throw { message: __('Category is required') };
    if (!articles) throw { message: __('Articles are required') };
  },
});

export const mergeCategory = createResource({
  url: "helpdesk.api.knowledge_base.merge_category",
  makeParams({ source, target }) {
    return {
      source,
      target,
    };
  },
  //// Neoffice — wrapped in __() so the French catalogue can translate it; .ts literals were invisible to the extractor before this commit (79c105405 "feat(i18n): the TypeScript strings enter the catalogue — 1311 / 1311")
  validate({ source, target }) {
    if (!source) throw { message: __('Category is required') };
    if (!target) throw { message: __('Target is required') };
  },
});

// `data` is null when the category's articles differ in access.
export function useCategoryVisibility(
  category: Ref<string | null | undefined>
) {
  const visibility = createResource({
    url: "helpdesk.api.knowledge_base.get_category_visibility",
  });
  watch(
    category,
    (name) =>
      name ? visibility.submit({ category: name }) : visibility.reset(),
    { immediate: true }
  );
  return visibility;
}
