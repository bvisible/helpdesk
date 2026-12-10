<template>
  <Dialog
    v-model:open="model"
    :title="__('Create Customer')"
    size="lg"
    @after-leave="reset"
  >
    <template #default>
      <div>
        <div class="flex flex-col gap-3">
          <ImageAvatar
            v-model="state.image"
            :label="__('Logo')"
            :fallback-label="state.name || __('Customer')"
            shape="square"
          />

          <!-- //// Neoffice — wrapped in __(): example values shown in the fields, upstream showed them as plain attributes -->
          <FormControl
            size="sm"
            type="text"
            :label="__('Name')"
            :required="true"
            :placeholder="__('Frappe')"
            v-model="state.name"
          />

          <div class="grid grid-cols-2 gap-4">
            <FormControl
              type="select"
              :label="__('Customer Type')"
              :options="customerTypeOptions"
              v-model="state.customerType"
            />
            <!-- //// Neoffice — wrapped in __(): example values shown in the fields, upstream showed them as plain attributes -->
            <Link
              :label="__('Country')"
              :placeholder="__('India')"
              doctype="Country"
              v-model="state.country"
            >
              <template #prefix>
                <LucideMapPin class="size-4 mr-1.5" />
              </template>
            </Link>
          </div>

          <!-- //// Neoffice — wrapped in __(): example values shown in the fields, upstream showed them as plain attributes -->
          <FormControl
            type="text"
            :label="__('Domain')"
            :placeholder="__('frappe.io')"
            v-model="state.domain"
          >
            <template #prefix>
              <LucideGlobe class="size-4" />
            </template>
          </FormControl>
        </div>

        <hr class="my-5 border-outline-gray-2" />

        <div class="flex flex-col gap-3">
          <h3 class="text-base-medium text-ink-gray-8">
            {{ __("Primary Contact") }}
          </h3>
          <div class="grid grid-cols-2 gap-4">
            <!-- //// Neoffice — wrapped in __(): example values shown in the fields, upstream showed them as plain attributes -->
            <FormControl
              type="text"
              :label="__('First Name')"
              :placeholder="__('John')"
              v-model="primaryContact.firstName"
            />
            <!-- //// Neoffice — wrapped in __(): example values shown in the fields, upstream showed them as plain attributes -->
            <FormControl
              type="text"
              :label="__('Last Name')"
              :placeholder="__('Doe')"
              v-model="primaryContact.lastName"
            />
          </div>
          <!-- //// Neoffice — wrapped in __(): example values shown in the fields, upstream showed them as plain attributes -->
          <FormControl
            type="email"
            :label="__('Email')"
            :placeholder="__('name@company.com')"
            v-model="primaryContact.email"
          >
            <template #prefix>
              <LucideMail class="size-4" />
            </template>
          </FormControl>
          <PhoneControl
            :label="__('Mobile Number')"
            v-model="primaryContact.mobileNo"
          />
        </div>
      </div>
    </template>

    <template #actions>
      <div class="flex justify-end gap-2">
        <Button
          :label="__('Create')"
          theme="gray"
          variant="solid"
          :loading="customerResource.loading"
          @click.prevent="addCustomer"
        />
      </div>
    </template>
  </Dialog>
</template>

<script setup lang="ts">
import ImageAvatar from "@/components/ImageAvatar.vue";
import {
  customerTypeOptions,
  useNewCustomerForm,
} from "@/composables/customer";
import { __ } from "@/translation";
import type { Resource } from "@/types";
import { getErrorMessage, validateEmailWithZod } from "@/utils";
import { Button, Dialog, FormControl, createResource, toast } from "frappe-ui";
import { useRouter } from "vue-router";
import LucideGlobe from "~icons/lucide/globe";
import LucideMail from "~icons/lucide/mail";
import LucideMapPin from "~icons/lucide/map-pin";
import Link from "../frappe-ui/Link.vue";
//// Neoffice — upstream's PhoneControl draws a country selector of its own and saves any text as a phone number; the design system's one
//// phone field takes its place (PhoneControl/NeoPhoneField.vue), and the window asks phoneGuard before it saves.
import PhoneControl from "../frappe-ui/PhoneControl/NeoPhoneField.vue";
import { phoneNumbersAreAcceptable } from "../frappe-ui/PhoneControl/phoneGuard";

const model = defineModel<boolean>({ default: false });
const router = useRouter();

const { state, primaryContact, reset } = useNewCustomerForm();

const customerResource: Resource = createResource({
  url: "helpdesk.api.customer.create_customer",
  method: "POST",
  onSuccess: (data: { name: string; invited_emails: string[] }) => {
    router.push({ name: "Customer", params: { id: data.name } });
    const invited = data.invited_emails?.[0];
    toast.success(
      invited
        ? __("Customer created · invitation sent to {0}", invited)
        : __("Customer created")
    );
  },
  onError: (error: unknown) => {
    getErrorMessage(error, true);
  },
});

function addCustomer() {
  if (!state.name) {
    toast.error(__("Name is required"));
    return;
  }
  //// Neoffice — upstream saved any text as a phone number: the phone field of the design system refuses a number that is not one,
  //// and the window must not save what it refuses (PhoneControl/phoneGuard.ts).
  if (!phoneNumbersAreAcceptable()) return;
  if (!validatePrimaryContact()) return;

  customerResource.submit({
    customer: {
      customer_name: state.name,
      customer_type: state.customerType,
      domain: state.domain,
      image: state.image,
      country: state.country,
    },
    primary_contact: hasPrimaryContactData()
      ? {
          first_name: primaryContact.firstName,
          last_name: primaryContact.lastName,
          email: primaryContact.email,
          mobile_no: primaryContact.mobileNo,
        }
      : null,
  });
}

function validatePrimaryContact(): boolean {
  if (!hasPrimaryContactData()) return true;
  if (!primaryContact.firstName) {
    toast.error(__("Enter the primary contact's first name"));
    return false;
  }
  if (!primaryContact.email) {
    toast.error(__("Enter the primary contact's email"));
    return false;
  }
  if (!validateEmailWithZod(primaryContact.email)) {
    toast.error(__("Invalid email address"));
    return false;
  }
  return true;
}

function hasPrimaryContactData(): boolean {
  return Boolean(
    primaryContact.firstName ||
      primaryContact.lastName ||
      primaryContact.email ||
      primaryContact.mobileNo
  );
}
</script>
