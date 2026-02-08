export const environment = {
  production: true,
  apiUrl: 'https://1t75jemg1i.execute-api.us-east-1.amazonaws.com/dev',
  sqsQueueUrl: 'https://sqs.us-east-1.amazonaws.com/956718674246/cyber-shield-logs-queue',
  region: 'us-east-1',
  appSync: {
    endpoint: 'https://your-appsync-endpoint.appsync-api.us-east-1.amazonaws.com/graphql',
    region: 'us-east-1',
    authenticationType: 'AMAZON_COGNITO_USER_POOLS',
    userPoolId: 'us-east-1_XXXXXXXXX'
  }
};
