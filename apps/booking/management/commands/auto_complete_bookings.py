from django.core.management.base import BaseCommand
from django.utils import timezone
from apps.booking.models import BookingRequest, BookingUsage
from apps.system_admin.models import SystemLog


class Command(BaseCommand):
    help = '自动完成过期的预约'

    def handle(self, *args, **options):
        current_time = timezone.now()
        
        # 查找已过期但未完成的预约
        expired_bookings = BookingRequest.objects.filter(
            status='APPROVED',
            end_time__lt=current_time
        )
        
        completed_count = 0
        
        for booking in expired_bookings:
            try:
                # 检查是否有使用记录
                usage = BookingUsage.objects.filter(booking=booking).first()
                
                if usage and usage.actual_start_time and not usage.is_completed:
                    # 有使用记录且已开始使用但未完成，自动完成
                    usage.actual_end_time = booking.end_time
                    usage.is_completed = True
                    usage.usage_notes += f'\n[系统自动完成于 {current_time}]'
                    usage.save()
                    
                    # 更新设备状态
                    if booking.equipment:
                        booking.equipment.status = 'AVAILABLE'
                        booking.equipment.save()
                    
                    # 更新预约状态
                    booking.status = 'COMPLETED'
                    booking.save()
                    
                    completed_count += 1
                    self.stdout.write(f'自动完成预约: {booking.booking_id}')
                    
                elif not usage or not usage.actual_start_time:
                    # 没有使用记录或未开始使用，标记为已取消
                    booking.status = 'CANCELLED'
                    booking.save()
                    
                    completed_count += 1
                    self.stdout.write(f'自动取消未使用的预约: {booking.booking_id}')
                    
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'处理预约 {booking.booking_id} 时出错: {str(e)}')
                )
        
        self.stdout.write(
            self.style.SUCCESS(f'成功处理了 {completed_count} 个过期预约')
        )