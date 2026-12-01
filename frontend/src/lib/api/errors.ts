export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message);
  }
}

export function errorMessage(error: unknown): string {
  if (error instanceof ApiError) return error.message;
  if (error instanceof DOMException && error.name === "TimeoutError")
    return "The API took too long to respond.";
  if (error instanceof TypeError) return "Cannot connect to the local API.";
  return error instanceof Error
    ? error.message
    : "The request could not be completed.";
}
