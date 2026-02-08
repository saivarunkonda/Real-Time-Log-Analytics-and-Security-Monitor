// This file can be replaced during build by using the `fileReplacements` array.
// `ng build` replaces `environment.ts` with `environment.prod.ts`.

export const environment = {
  production: false,
  apiUrl: 'https://1t75jemg1i.execute-api.us-east-1.amazonaws.com/dev',
  sqsQueueUrl: 'https://sqs.us-east-1.amazonaws.com/956718674246/cyber-shield-logs-queue',
  region: 'us-east-1',
  appSync: {
    endpoint: 'https://your-appsync-endpoint.appsync-api.us-east-1.amazonaws.com/graphql',
    region: 'us-east-1',
    authenticationType: 'API_KEY',
    apiKey: 'da2-XXXXXXXXXXXXXXXXXXXXXXXXXX'
  }
};
