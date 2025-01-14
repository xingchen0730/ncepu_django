// 分页响应接口
export interface PaginatedResponse<T> {
  count: number; // 总记录数
  next: string | null; // 下一页URL
  previous: string | null; // 上一页URL
  page_size: number; // 每页大小
  current_page: number; // 当前页码
  results: T[]; // 数据列表
}
