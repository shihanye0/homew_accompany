"""
存储和网络优化测试

测试数据清理、数据采样、批量上传和数据压缩功能。
"""

import sys
import os
import asyncio
import json
from datetime import datetime, timedelta

# 添加src目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from utils.data_sampler import DataSampler
from utils.batch_uploader import BatchUploader, StatisticsUploader, EventUploader
from utils.data_compressor import DataCompressor, HTTPCompressor


def test_data_sampler():
    """测试数据采样器"""
    print("\n=== 测试数据采样器 ===")
    
    sampler = DataSampler(sample_rate=10)
    
    # 测试基本采样
    print("\n1. 测试基本采样（每10条采样1条）")
    sampled_count = 0
    for i in range(100):
        if sampler.should_sample():
            sampled_count += 1
    print(f"   100条数据采样了 {sampled_count} 条")
    assert sampled_count == 10, "采样率不正确"
    
    # 测试趋势数据采样
    print("\n2. 测试趋势数据采样")
    data_points = list(range(1000))
    sampled = sampler.sample_trend_data(data_points, max_points=100)
    print(f"   1000个数据点采样为 {len(sampled)} 个点")
    assert len(sampled) == 100, "趋势采样数量不正确"
    
    # 测试时间序列采样
    print("\n3. 测试时间序列采样")
    now = datetime.now()
    time_series = [
        (now + timedelta(seconds=i), i * 10)
        for i in range(300)  # 5分钟的数据，每秒一个点
    ]
    sampled_ts = sampler.sample_time_series(time_series, interval_seconds=60)
    print(f"   300个时间点采样为 {len(sampled_ts)} 个点（60秒间隔）")
    assert len(sampled_ts) <= 6, "时间序列采样数量不正确"
    
    # 测试重要性采样
    print("\n4. 测试重要性采样")
    # 创建有变化的数据
    important_data = []
    for i in range(100):
        if i % 20 == 0:
            value = 100  # 峰值
        else:
            value = 50  # 平稳值
        important_data.append((i, value))
    
    sampled_important = sampler.sample_by_importance(important_data, max_points=20)
    print(f"   100个数据点基于重要性采样为 {len(sampled_important)} 个点")
    
    # 测试聚合采样
    print("\n5. 测试聚合采样")
    agg_data = [(i, i * 2) for i in range(100)]
    sampled_agg = sampler.sample_aggregated(agg_data, bucket_size=10, aggregation='avg')
    print(f"   100个数据点聚合采样为 {len(sampled_agg)} 个点（桶大小10）")
    assert len(sampled_agg) == 10, "聚合采样数量不正确"
    
    print("\n✅ 数据采样器测试通过")


async def test_batch_uploader():
    """测试批量上传器"""
    print("\n=== 测试批量上传器 ===")
    
    # 模拟上传函数
    uploaded_data = []
    
    async def mock_upload(data):
        uploaded_data.extend(data)
        return True
    
    # 测试基本批量上传
    print("\n1. 测试基本批量上传")
    uploader = BatchUploader(batch_size=5, interval=10, upload_func=mock_upload)
    
    # 添加4条数据，不应触发上传
    for i in range(4):
        triggered = await uploader.add_data({'id': i, 'value': i * 10})
        assert not triggered, f"不应在第{i+1}条数据时触发上传"
    
    # 添加第5条数据，应触发上传
    triggered = await uploader.add_data({'id': 4, 'value': 40})
    assert triggered, "应在第5条数据时触发上传"
    assert len(uploaded_data) == 5, "应上传5条数据"
    
    print(f"   批量上传成功: {len(uploaded_data)} 条数据")
    
    # 测试强制刷新
    print("\n2. 测试强制刷新")
    uploaded_data.clear()
    uploader2 = BatchUploader(batch_size=10, interval=60, upload_func=mock_upload)
    
    # 添加3条数据
    for i in range(3):
        await uploader2.add_data({'id': i, 'value': i * 10})
    
    # 强制刷新
    success = await uploader2.flush()
    assert success, "强制刷新应成功"
    assert len(uploaded_data) == 3, "应上传3条数据"
    
    print(f"   强制刷新成功: {len(uploaded_data)} 条数据")
    
    # 测试统计信息
    print("\n3. 测试统计信息")
    stats = uploader2.get_statistics()
    print(f"   上传次数: {stats['upload_count']}")
    print(f"   错误次数: {stats['error_count']}")
    print(f"   缓冲区大小: {stats['buffer_size']}")
    
    # 测试专用上传器
    print("\n4. 测试专用上传器")
    uploaded_data.clear()
    
    stats_uploader = StatisticsUploader(upload_func=mock_upload)
    event_uploader = EventUploader(upload_func=mock_upload)
    
    # 添加统计数据
    for i in range(5):
        await stats_uploader.add_data({'type': 'stats', 'value': i})
    
    # 添加事件数据
    for i in range(5):
        await event_uploader.add_data({'type': 'event', 'value': i})
    
    print(f"   统计数据上传: {len([d for d in uploaded_data if d.get('type') == 'stats'])} 条")
    print(f"   事件数据上传: {len([d for d in uploaded_data if d.get('type') == 'event'])} 条")
    
    print("\n✅ 批量上传器测试通过")


def test_data_compressor():
    """测试数据压缩器"""
    print("\n=== 测试数据压缩器 ===")
    
    # 测试JSON压缩
    print("\n1. 测试JSON压缩")
    test_data = {
        'user_id': 123,
        'session_id': 456,
        'focus_scores': [85.5, 82.3, 90.1, 88.7, 86.2] * 20,  # 重复数据
        'posture_stats': {
            'normal': 0.60,
            'head_down': 0.25,
            'laying': 0.15
        },
        'timestamp': datetime.now().isoformat()
    }
    
    compressed = DataCompressor.compress_json(test_data)
    decompressed = DataCompressor.decompress_json(compressed)
    
    assert decompressed == test_data, "压缩解压后数据不一致"
    
    stats = DataCompressor.get_compression_stats(test_data, compressed)
    print(f"   原始大小: {stats['original_size']} 字节")
    print(f"   压缩大小: {stats['compressed_size']} 字节")
    print(f"   压缩率: {stats['compression_ratio']:.1f}%")
    print(f"   节省空间: {stats['size_reduction']} 字节")
    
    # 测试压缩阈值
    print("\n2. 测试压缩阈值")
    small_data = {'id': 1, 'value': 10}
    large_data = {'data': 'x' * 2000}
    
    should_compress_small = DataCompressor.should_compress(small_data)
    should_compress_large = DataCompressor.should_compress(large_data)
    
    print(f"   小数据（<1KB）应压缩: {should_compress_small}")
    print(f"   大数据（>1KB）应压缩: {should_compress_large}")
    
    assert not should_compress_small, "小数据不应压缩"
    assert should_compress_large, "大数据应压缩"
    
    # 测试条件压缩
    print("\n3. 测试条件压缩")
    small_result, small_compressed = DataCompressor.compress_if_needed(small_data)
    large_result, large_compressed = DataCompressor.compress_if_needed(large_data)
    
    print(f"   小数据压缩: {small_compressed}")
    print(f"   大数据压缩: {large_compressed}")
    
    assert not small_compressed, "小数据不应被压缩"
    assert large_compressed, "大数据应被压缩"
    
    # 测试HTTP压缩
    print("\n4. 测试HTTP压缩")
    request_data = {'data': 'x' * 2000}
    compressed_body, headers = HTTPCompressor.compress_request_body(request_data)
    
    print(f"   请求体大小: {len(compressed_body)} 字节")
    print(f"   Content-Encoding: {headers.get('Content-Encoding', 'none')}")
    
    # 解压响应
    decompressed_response = HTTPCompressor.decompress_response_body(
        compressed_body,
        content_encoding=headers.get('Content-Encoding')
    )
    
    assert decompressed_response == request_data, "HTTP压缩解压后数据不一致"
    
    print("\n✅ 数据压缩器测试通过")


def test_compression_performance():
    """测试压缩性能"""
    print("\n=== 测试压缩性能 ===")
    
    import time
    
    # 创建大量数据
    large_dataset = {
        'sessions': [
            {
                'id': i,
                'user_id': 123,
                'focus_score': 85.5 + (i % 10),
                'duration': 3600,
                'events': [
                    {'type': 'head_down', 'count': 5},
                    {'type': 'laying', 'count': 2},
                    {'type': 'look_around', 'count': 3}
                ]
            }
            for i in range(100)
        ]
    }
    
    # 测试压缩时间
    start_time = time.time()
    compressed = DataCompressor.compress_json(large_dataset)
    compress_time = (time.time() - start_time) * 1000
    
    # 测试解压时间
    start_time = time.time()
    decompressed = DataCompressor.decompress_json(compressed)
    decompress_time = (time.time() - start_time) * 1000
    
    stats = DataCompressor.get_compression_stats(large_dataset, compressed)
    
    print(f"\n   数据集大小: 100个会话")
    print(f"   原始大小: {stats['original_size']} 字节")
    print(f"   压缩大小: {stats['compressed_size']} 字节")
    print(f"   压缩率: {stats['compression_ratio']:.1f}%")
    print(f"   压缩时间: {compress_time:.2f}ms")
    print(f"   解压时间: {decompress_time:.2f}ms")
    
    assert decompressed == large_dataset, "大数据集压缩解压后不一致"
    
    print("\n✅ 压缩性能测试通过")


async def main():
    """运行所有测试"""
    print("=" * 60)
    print("存储和网络优化测试")
    print("=" * 60)
    
    try:
        # 数据采样测试
        test_data_sampler()
        
        # 批量上传测试
        await test_batch_uploader()
        
        # 数据压缩测试
        test_data_compressor()
        
        # 压缩性能测试
        test_compression_performance()
        
        print("\n" + "=" * 60)
        print("✅ 所有测试通过！")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True


if __name__ == '__main__':
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
