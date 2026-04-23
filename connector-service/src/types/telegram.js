import { z } from "zod";

export const telegramUpdateSchema = z.object({
  update_id: z.number(),
  message: z
    .object({
      message_id: z.number(),
      date: z.number(),
      text: z.string().min(1).optional(),
      chat: z.object({
        id: z.number()
      }),
      from: z
        .object({
          id: z.number()
        })
        .optional()
    })
    .optional()
});
