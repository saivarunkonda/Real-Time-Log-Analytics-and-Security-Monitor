/**
 * Type declarations for optional modules
 * These modules may not be installed in all environments
 */

declare module '@apollo/client' {
  export interface ApolloClientOptions {
    [key: string]: any;
  }

  export interface InMemoryCacheConfig {
    [key: string]: any;
  }

  export class ApolloClient {
    constructor(options: ApolloClientOptions);
    query(options: any): Promise<any>;
    subscribe(options: any): any;
    mutate(options: any): Promise<any>;
  }

  export class InMemoryCache {
    constructor(config?: InMemoryCacheConfig);
  }

  export class HttpLink {
    constructor(options: any);
  }

  export function gql(strings: TemplateStringsArray, ...values: any[]): any;
}

declare module 'graphql' {
  export interface DocumentNode {
    [key: string]: any;
  }
  
  export function buildSchema(sdl: string): any;
  export function printSchema(schema: any): string;
}
