from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .schedulers import scheduler_manager
from django_apscheduler.models import DjangoJob, DjangoJobExecution


class SchedulerViewSet(viewsets.ViewSet):
    """定时任务管理视图"""

    @action(detail=False, methods=['get'])
    def jobs(self, request):
        """获取所有定时任务"""
        jobs = []
        for job in scheduler_manager.scheduler.get_jobs():
            jobs.append({
                'id': job.id,
                'name': job.name,
                'func': job.func.__name__,
                'trigger': str(job.trigger),
                'next_run_time': job.next_run_time.strftime('%Y-%m-%d %H:%M:%S') if job.next_run_time else None,
                'running': job.next_run_time is not None
            })
        return Response({
            'jobs': jobs,
            'scheduler_running': scheduler_manager.scheduler.state == 1  # 1 表示运行中
        })

    @action(detail=False, methods=['post'])
    def start(self, request):
        """启动调度器"""
        scheduler_manager.start()
        return Response({'message': '调度器已启动'})

    @action(detail=False, methods=['post'])
    def shutdown(self, request):
        """关闭调度器"""
        scheduler_manager.shutdown()
        return Response({'message': '调度器已关闭'})

    @action(detail=True, methods=['post'])
    def pause_job(self, request, pk=None):
        """暂停指定任务"""
        scheduler_manager.scheduler.pause_job(pk)
        return Response({'message': f'任务 {pk} 已暂停'})

    @action(detail=True, methods=['post'])
    def resume_job(self, request, pk=None):
        """恢复指定任务"""
        scheduler_manager.scheduler.resume_job(pk)
        return Response({'message': f'任务 {pk} 已恢复'})

    @action(detail=False, methods=['post'])
    def cleanup(self, request):
        """清理所有任务"""
        try:
            from .tasks import cleanup_jobs
            cleanup_jobs()
            return Response({'message': '清理成功'})
        except Exception as e:
            return Response({'error': str(e)}, status=400)

    @action(detail=True, methods=['delete'])
    def delete_job(self, request, pk=None):
        """删除指定任务"""
        try:
            DjangoJob.objects.filter(id=pk).delete()
            DjangoJobExecution.objects.filter(job_id=pk).delete()
            return Response({'message': '删除成功'})
        except Exception as e:
            return Response({'error': str(e)}, status=400)
